#include "media.h"

typedef U32 (WIN *ThreadBody)(void *);
typedef Handle (WIN *SpawnThread)(void *, U32, ThreadBody, void *, U32, U32 *);
typedef U32 (WIN *FileAttributes)(const Wide *);
typedef U32 (WIN *DirectoryQuery)(U32, Wide *);

typedef struct {
    void *handle;
    void *device;
    U32 width, height, image_width, image_height, uploaded_revision;
} FrameTexture;

struct MenuVideo {
    const char *name;
    const Wide *gif;
    const Wide *mp4;
    const void *native_image;
    U32 last_visible;
    U32 retry_after;
    int worker_started;
    int lock_word;
    MenuFrame frame;
    FrameTexture texture;
    U32 first_drawn_revision;
    int drew_first, drew_motion, logged_error;
};

static MenuVideo main_menu = {
    .name = "main-menu", .gif = u"media\\main-menu.gif", .mp4 = u"media\\main-menu.mp4"
};
static MenuVideo loading_screen = {
    .name = "loading-screen", .gif = u"media\\loading-screen.gif", .mp4 = u"media\\loading-screen.mp4"
};

static Handle kernel_library(void)
{
    return PTR(Handle (WIN *)(const char *), 0xbd0134)("kernel32.dll");
}

static U32 executable_directory(Wide *path, U32 capacity)
{
    U32 length = PTR(U32 (WIN *)(Handle, Wide *, U32), 0xbd0174)(0, path, capacity);
    if (!length || length >= capacity)
        return 0;
    while (length && path[length - 1] != '\\' && path[length - 1] != '/')
        --length;
    return length;
}

static int append_filename(Wide *path, U32 capacity, U32 length, const Wide *name)
{
    if (!length || length >= capacity)
        return 0;
    if (path[length - 1] != '\\' && path[length - 1] != '/') {
        if (length + 1 >= capacity)
            return 0;
        path[length++] = '\\';
    }
    while (length + 1 < capacity && *name)
        path[length++] = *name++;
    path[length] = 0;
    return !*name;
}

static void menu_log(const MenuVideo *video, const char *line)
{
    Handle kernel = kernel_library();
    Handle (WIN *open)(const Wide *, U32, U32, void *, U32, U32, Handle) =
        system_symbol(kernel, "CreateFileW");
    int (WIN *write)(Handle, const char *, U32, U32 *, void *) =
        system_symbol(kernel, "WriteFile");
    if (!open || !write)
        return;
    Wide path[1024];
    U32 capacity = sizeof(path) / sizeof(*path);
    Handle file = (Handle)-1;
    const Wide *name = u"menu-video.log";
    if (append_filename(path, capacity, executable_directory(path, capacity), name))
        file = open(path, 4, 3, 0, 4, 0x80, 0);
    if (file == (Handle)-1) {
        DirectoryQuery temp = system_symbol(kernel, "GetTempPathW");
        if (temp && append_filename(path, capacity, temp(capacity, path), name))
            file = open(path, 4, 3, 0, 4, 0x80, 0);
    }
    if (file != (Handle)-1) {
        char full_line[128];
        U32 bytes = 0, written;
        const char *name = video->name;
        while (*name)
            full_line[bytes++] = *name++;
        full_line[bytes++] = ' ';
        while (*line && bytes < sizeof(full_line))
            full_line[bytes++] = *line++;
        write(file, full_line, bytes, &written, 0);
        PTR(int (WIN *)(Handle), 0xbd01fc)(file);
    }
}

static int take_frame_lock(MenuVideo *video)
{
    return !__atomic_exchange_n(&video->lock_word, 1, __ATOMIC_ACQUIRE);
}

static void give_frame_lock(MenuVideo *video)
{
    __atomic_store_n(&video->lock_word, 0, __ATOMIC_RELEASE);
}

int menu_wanted(const MenuVideo *video)
{
    return TICKS() - __atomic_load_n(&video->last_visible, __ATOMIC_RELAXED) <= 1200u;
}

int wait_while_visible(const MenuVideo *video, U32 deadline)
{
    for (;;) {
        if (!menu_wanted(video))
            return 0;
        int remaining = (int)(deadline - TICKS());
        if (remaining <= 0)
            return 1;
        SLEEP(remaining < 20 ? remaining : 20);
    }
}

void publish_frame(MenuVideo *video, const Byte *top, int stride, U32 width, U32 height, int opaque)
{
    if (!top || !image_size_ok(width, height))
        return;
    while (!take_frame_lock(video)) {
        if (!menu_wanted(video))
            return;
        SLEEP(1);
    }
    if (video->frame.width != width || video->frame.height != height || !video->frame.pixels) {
        Byte *replacement = allocate(width * height * 4);
        if (!replacement) {
            give_frame_lock(video);
            return;
        }
        deallocate(video->frame.pixels);
        video->frame.pixels = replacement;
        video->frame.width = width;
        video->frame.height = height;
    }
    for (U32 y = 0; y < height; ++y) {
        Byte *dst = video->frame.pixels + y * width * 4;
        const Byte *src = top + (int)y * stride;
        copy_pixels(dst, src, width);
        if (opaque)
            for (U32 x = 0; x < width; ++x)
                dst[x * 4 + 3] = 255;
    }
    __atomic_add_fetch(&video->frame.revision, 1, __ATOMIC_RELEASE);
    give_frame_lock(video);
}

static int file_exists(FileAttributes attributes, const Wide *path)
{
    U32 result = attributes(path);
    return result != 0xffffffffu && !(result & 0x10);
}

static int play_from_directory(MenuVideo *video, FileAttributes attributes, Wide *path, U32 capacity, U32 length)
{
    U32 before = video->frame.revision;
    if (append_filename(path, capacity, length, video->gif) &&
        file_exists(attributes, path)) {
        menu_log(video, "Opening GIF\r\n");
        play_menu_gif(video, path);
        if (before == video->frame.revision)
            menu_log(video, "GIF failed before the first frame\r\n");
        else
            return 1;
    }
    if (menu_wanted(video) && append_filename(path, capacity, length, video->mp4) &&
        file_exists(attributes, path)) {
        menu_log(video, "Opening MP4\r\n");
        play_menu_mp4(video, path);
        if (before == video->frame.revision)
            menu_log(video, "MP4 failed before the first frame\r\n");
        else
            return 1;
    }
    return 0;
}

static U32 WIN background_thread(void *context)
{
    MenuVideo *video = context;
    Handle kernel = kernel_library();
    FileAttributes attributes = system_symbol(kernel, "GetFileAttributesW");
    DirectoryQuery current = system_symbol(kernel, "GetCurrentDirectoryW");
    if (!attributes) {
        menu_log(video, "GetFileAttributesW unavailable\r\n");
        return 0;
    }

    for (;;) {
        if (!menu_wanted(video)) {
            SLEEP(100);
            continue;
        }
        Wide path[1024];
        U32 capacity = sizeof(path) / sizeof(*path);
        U32 length = executable_directory(path, capacity);
        int played = play_from_directory(video, attributes, path, capacity, length);
        if (!played && current && menu_wanted(video)) {
            Wide work_path[1024];
            U32 work_length = current(capacity, work_path);
            U32 exe_length = length;
            if (exe_length && (path[exe_length - 1] == '\\' || path[exe_length - 1] == '/'))
                --exe_length;
            if (work_length && work_length < capacity && work_path[work_length - 1] == '\\')
                --work_length;
            U32 same = 0;
            while (same < work_length && same < exe_length && work_path[same] == path[same])
                ++same;
            if (same != work_length || same != exe_length)
                played = play_from_directory(video, attributes, work_path, capacity, work_length);
        }
        if (!played && menu_wanted(video))
            menu_log(video, "No playable GIF or MP4 found\r\n");
        while (menu_wanted(video))
            SLEEP(100);
        // Keep the last frame for the next screen transition.
    }
}

typedef struct {
    U32 x, y, width, height;
    float min_depth, max_depth;
} Viewport;

typedef struct {
    int pitch;
    void *bits;
} LockedRect;

typedef struct {
    float x, y, z, rhw;
    U32 color;
    float u, v;
} Vertex;

enum {
    DEVICE_TEST = 3, DEVICE_CREATE_TEXTURE = 23, DEVICE_GET_VIEWPORT = 48,
    DEVICE_SET_RENDER = 57, DEVICE_STATE_BLOCK = 59, DEVICE_TEXTURE = 65,
    DEVICE_STAGE = 67, DEVICE_SAMPLER = 69, DEVICE_DRAW_UP = 83,
    DEVICE_FVF = 89, DEVICE_VERTEX_SHADER = 92, DEVICE_PIXEL_SHADER = 107,
    TEXTURE_LOCK = 19, TEXTURE_UNLOCK = 20
};

static void activate_video(MenuVideo *video)
{
    U32 now = TICKS();
    __atomic_store_n(&video->last_visible, now, __ATOMIC_RELAXED);
    if (!video->worker_started && (!video->retry_after || (int)(now - video->retry_after) >= 0)) {
        Handle thread = PTR(SpawnThread, 0xbd0260)(0, 0, background_thread, video, 0, 0);
        if (thread) {
            PTR(int (WIN *)(Handle), 0xbd01fc)(thread);
            video->worker_started = 1;
        } else {
            video->retry_after = now + 2000;
        }
    }
}

void prewarm_backdrops(void)
{
    menu_log(&main_menu, "Animated backdrop patch loaded\r\n");
    activate_video(&main_menu);
    activate_video(&loading_screen);
}

static void clear_texture(FrameTexture *texture)
{
    drop(texture->handle);
    *texture = (FrameTexture){0};
}

static void release_idle_texture(MenuVideo *video, int keep_for_transitions)
{
    FrameTexture *texture = &video->texture;
    if (texture->handle && (texture->device != PTR(void *, 0xdd3474) ||
                            (!keep_for_transitions && !menu_wanted(video))))
        clear_texture(texture);
}

void menu_video_idle(void)
{
    release_idle_texture(&main_menu, 1);
    release_idle_texture(&loading_screen, 0);
}

static U32 power_of_two(U32 size)
{
    U32 rounded = 1;
    while (rounded < size)
        rounded <<= 1;
    return rounded;
}

static void upload_frame(MenuVideo *video, void *device)
{
    if (!take_frame_lock(video))
        return;
    const MenuFrame *frame = &video->frame;
    FrameTexture *texture = &video->texture;
    if (!frame->pixels || (texture->handle && texture->uploaded_revision == frame->revision))
        goto done;

    U32 width = frame->width, height = frame->height;
    if (!texture->handle || texture->width < width || texture->height < height) {
        clear_texture(texture);
        U32 tw = power_of_two(width), th = power_of_two(height);
        // Managed D3D9 A8R8G8B8 texture survives an ordinary device reset.
        if (COM(device, DEVICE_CREATE_TEXTURE, U32,U32,U32,U32,U32,U32,void **,Handle *)(
                device, tw, th, 1, 0, 21, 1, &texture->handle, 0) < 0 || !texture->handle)
            goto done;
        texture->device = device;
        texture->width = tw;
        texture->height = th;
    }
    LockedRect rect;
    if (COM(texture->handle, TEXTURE_LOCK, U32, LockedRect *, const void *, U32)(
            texture->handle, 0, &rect, 0, 0) >= 0) {
        if (rect.bits && rect.pitch >= (int)(width * 4)) {
            for (U32 y = 0; y < height; ++y)
                copy_pixels((Byte *)rect.bits + y * rect.pitch,
                            frame->pixels + y * width * 4, width);
            texture->image_width = width;
            texture->image_height = height;
            texture->uploaded_revision = frame->revision;
        }
        COM(texture->handle, TEXTURE_UNLOCK, U32)(texture->handle, 0);
    }
done:
    give_frame_lock(video);
}

void make_menu_quad(Vertex quad[4], const Viewport *view, U32 image_width, U32 image_height,
                    U32 surface_width, U32 surface_height, U32 color)
{
    float u1 = (float)image_width / surface_width;
    float v1 = (float)image_height / surface_height;
    float view_ratio = (float)view->width / view->height;
    float image_ratio = (float)image_width / image_height;
    float u0 = 0, v0 = 0;
    if (image_ratio > view_ratio) {
        u0 = u1 * (1.0f - view_ratio / image_ratio) * 0.5f;
        u1 -= u0;
    } else {
        v0 = v1 * (1.0f - image_ratio / view_ratio) * 0.5f;
        v1 -= v0;
    }
    float left = (float)view->x - 0.5f, top = (float)view->y - 0.5f;
    float right = left + view->width, bottom = top + view->height;
    quad[0] = (Vertex){ left, top, 0, 1, color, u0, v0 };
    quad[1] = (Vertex){ right, top, 0, 1, color, u1, v0 };
    quad[2] = (Vertex){ left, bottom, 0, 1, color, u0, v1 };
    quad[3] = (Vertex){ right, bottom, 0, 1, color, u1, v1 };
}

static int draw_texture(void *device, const FrameTexture *texture, U32 color)
{
    Viewport view;
    if (COM(device, DEVICE_GET_VIEWPORT, Viewport *)(device, &view) < 0 ||
        !view.width || !view.height)
        return 0;

    void *state = 0;
    if (COM(device, DEVICE_STATE_BLOCK, U32, void **)(device, 1, &state) < 0 || !state)
        return 0;
    static const U32 render_states[][2] = {
        {7, 0}, {8, 3}, {14, 0}, {15, 0}, {19, 5}, {20, 6}, {22, 1},
        {27, 1}, {28, 0}, {52, 0}, {137, 0}, {152, 0}, {168, 15},
        {171, 1}, {174, 0}, {194, 0}, {206, 0}
    };
    static const U32 texture_states[][2] = {
        {1, 4}, {2, 2}, {3, 0}, {4, 4}, {5, 2}, {6, 0}, {11, 0}, {24, 0}
    };
    static const U32 sampler_states[][2] = {
        {1, 3}, {2, 3}, {5, 2}, {6, 2}, {7, 0}, {11, 0}
    };

    COM(device, DEVICE_VERTEX_SHADER, void *)(device, 0);
    COM(device, DEVICE_PIXEL_SHADER, void *)(device, 0);
    COM(device, DEVICE_FVF, U32)(device, 0x144); // D3DFVF_XYZRHW | D3DFVF_DIFFUSE | D3DFVF_TEX1
    COM(device, DEVICE_TEXTURE, U32, void *)(device, 0, texture->handle);
    for (U32 i = 0; i < sizeof(render_states) / sizeof(*render_states); ++i)
        COM(device, DEVICE_SET_RENDER, U32, U32)(device, render_states[i][0], render_states[i][1]);
    for (U32 i = 0; i < sizeof(texture_states) / sizeof(*texture_states); ++i)
        COM(device, DEVICE_STAGE, U32,U32,U32)(device, 0, texture_states[i][0], texture_states[i][1]);
    COM(device, DEVICE_STAGE, U32,U32,U32)(device, 1, 1, 1);
    for (U32 i = 0; i < sizeof(sampler_states) / sizeof(*sampler_states); ++i)
        COM(device, DEVICE_SAMPLER, U32,U32,U32)(device, 0, sampler_states[i][0], sampler_states[i][1]);

    Vertex quad[4];
    make_menu_quad(quad, &view, texture->image_width, texture->image_height,
                   texture->width, texture->height, color);
    HResult result = COM(device, DEVICE_DRAW_UP, U32,U32,const void *,U32)(
        device, 5, 2, quad, sizeof(Vertex));
    COM(state, 5)(state); // Apply restores the game's viewport, buffers and pipeline.
    drop(state);
    return result >= 0;
}

typedef struct {
    const void *image;
    float x1, y1, x2, y2;
    int render_pass;
} NativeBackground;

typedef void (THISCALL *SetBackground)(void *, const void *, int, float, float, float, float);

void THISCALL set_main_menu_background(void *display, const void *image, int slot,
                                      float x1, float y1, float x2, float y2)
{
    main_menu.native_image = image;
    activate_video(&main_menu);
    ((SetBackground)0x65c42c)(display, image, slot, x1, y1, x2, y2);
}

void THISCALL set_loading_background(void *display, const void *image, int slot,
                                     float x1, float y1, float x2, float y2)
{
    loading_screen.native_image = image;
    activate_video(&loading_screen);
    ((SetBackground)0x65c42c)(display, image, slot, x1, y1, x2, y2);
}

static int draw_animated_background(const NativeBackground *entry, int pass, U32 color)
{
    if (!entry->image || entry->render_pass != pass)
        return 0;
    MenuVideo *video;
    if (entry->image == main_menu.native_image)
        video = &main_menu;
    else if (entry->image == loading_screen.native_image)
        video = &loading_screen;
    else
        return 0;

    activate_video(video);
    void *device = PTR(void *, 0xdd3474);
    FrameTexture *texture = &video->texture;
    if (texture->handle && texture->device != device)
        clear_texture(texture);
    if (!device || COM(device, DEVICE_TEST)(device) < 0)
        return 0;
    upload_frame(video, device);
    if (!texture->image_width || !texture->image_height)
        return 0;
    if (!draw_texture(device, texture, color)) {
        if (!video->logged_error) {
            video->logged_error = 1;
            menu_log(video, "Direct3D could not draw the frame\r\n");
        }
        return 0;
    }
    if (!video->drew_first) {
        video->drew_first = 1;
        video->first_drawn_revision = texture->uploaded_revision;
        menu_log(video, "First frame drawn\r\n");
    } else if (!video->drew_motion && video->first_drawn_revision != texture->uploaded_revision) {
        video->drew_motion = 1;
        menu_log(video, "Animation frames advancing\r\n");
    }
    return 1;
}

void THISCALL draw_native_background(const NativeBackground *entry, void *display, int pass)
{
    if (!draw_animated_background(entry, pass, 0xffffffffu))
        ((void (THISCALL *)(const NativeBackground *, void *, int))0x65c529)(entry, display, pass);
}

void THISCALL draw_native_background_fade(const NativeBackground *entry, void *display, int pass,
                                         U32 color)
{
    if (!draw_animated_background(entry, pass, color))
        ((void (THISCALL *)(const NativeBackground *, void *, int, U32))0x65c5d3)(
            entry, display, pass, color);
}

void WIN loading_screen_sleep(U32 delay)
{
    // The title loop uses wall-clock time, so animation does not extend startup.
    if (__atomic_load_n(&loading_screen.frame.revision, __ATOMIC_ACQUIRE) && delay > 33)
        delay = 33;
    SLEEP(delay);
}
