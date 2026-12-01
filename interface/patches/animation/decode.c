#include "media.h"

typedef struct {
    U32 version;
    void *debug_callback;
    int no_thread, no_external_codecs;
} GdiStartup;

typedef struct {
    U32 id, length;
    Wide type, padding;
    void *value;
} GifProperty;

typedef int (WIN *ImageInfo)(void *, U32 *);
typedef int (WIN *FrameCount)(void *, const Guid *, U32 *);
typedef int (WIN *SelectFrame)(void *, const Guid *, U32);

static const Guid gif_time =
    GUID(0x6aedbd6d, 0x3fb5, 0x418a, 0x83,0xa6,0x7f,0x45,0x22,0x9d,0xc8,0x72);

static GifProperty *gif_delays(Handle dll, void *image)
{
    enum { FRAME_DELAY = 0x5100 };
    int (WIN *size)(void *, U32, U32 *) = system_symbol(dll, "GdipGetPropertyItemSize");
    int (WIN *read)(void *, U32, U32, GifProperty *) = system_symbol(dll, "GdipGetPropertyItem");
    U32 bytes = 0;
    if (!size || !read || size(image, FRAME_DELAY, &bytes) || bytes < sizeof(GifProperty) ||
        bytes > 1024 * 1024)
        return 0;
    GifProperty *property = allocate(bytes);
    if (!property)
        return 0;
    if (read(image, FRAME_DELAY, bytes, property) || property->type != 4 ||
        (U32)property->value < (U32)property + sizeof(GifProperty) ||
        (U32)property->value - (U32)property > bytes ||
        property->length > bytes - ((U32)property->value - (U32)property)) {
        deallocate(property);
        return 0;
    }
    return property;
}

void play_menu_gif(MenuVideo *stream, const Wide *path)
{
    Handle dll = system_library(u"gdiplus.dll");
    if (!dll)
        return;
    int (WIN *start)(U32 *, const GdiStartup *, void *) = system_symbol(dll, "GdiplusStartup");
    void (WIN *shutdown)(U32) = system_symbol(dll, "GdiplusShutdown");
    int (WIN *load)(const Wide *, void **) = system_symbol(dll, "GdipLoadImageFromFile");
    int (WIN *dispose)(void *) = system_symbol(dll, "GdipDisposeImage");
    ImageInfo width_of = system_symbol(dll, "GdipGetImageWidth");
    ImageInfo height_of = system_symbol(dll, "GdipGetImageHeight");
    FrameCount count = system_symbol(dll, "GdipImageGetFrameCount");
    SelectFrame select = system_symbol(dll, "GdipImageSelectActiveFrame");
    int (WIN *create)(int, int, int, int, Byte *, void **) =
        system_symbol(dll, "GdipCreateBitmapFromScan0");
    int (WIN *context)(void *, void **) = system_symbol(dll, "GdipGetImageGraphicsContext");
    int (WIN *del_context)(void *) = system_symbol(dll, "GdipDeleteGraphics");
    int (WIN *clear)(void *, U32) = system_symbol(dll, "GdipGraphicsClear");
    int (WIN *draw)(void *, void *, int, int, int, int) = system_symbol(dll, "GdipDrawImageRectI");
    int (WIN *flush)(void *, int) = system_symbol(dll, "GdipFlush");
    if (!start || !shutdown || !load || !dispose || !width_of || !height_of ||
        !count || !select || !create || !context || !del_context || !clear || !draw || !flush)
        goto unload;

    const GdiStartup settings = {1, 0, 0, 1};
    U32 token = 0;
    if (start(&token, &settings, 0))
        goto unload;
    void *image = 0, *canvas = 0, *graphics = 0;
    GifProperty *delays = 0;
    Byte *pixels = 0;
    U32 width, height, frames = 1;
    if (load(path, &image) || width_of(image, &width) || height_of(image, &height) ||
        !image_size_ok(width, height))
        goto done;
    if (count(image, &gif_time, &frames) || !frames)
        frames = 1;
    int stride = width * 4;
    pixels = allocate(stride * height);
    if (!pixels || create(width, height, stride, 0x26200a, pixels, &canvas) ||
        context(canvas, &graphics))
        goto done;
    if (frames > 1)
        delays = gif_delays(dll, image);

    for (U32 frame = 0; menu_wanted(stream); frame = (frame + 1 == frames) ? 0 : frame + 1) {
        if ((frames > 1 && select(image, &gif_time, frame)) || clear(graphics, 0) ||
            draw(graphics, image, 0, 0, width, height) || flush(graphics, 1))
            break;
        publish_frame(stream, pixels, stride, width, height, 0);
        U32 delay = 10;
        if (delays && frame < delays->length / 4)
            delay = ((const U32 *)delays->value)[frame];
        if (delay < 2)
            delay = 10;
        if (delay > 6000)
            delay = 6000;
        if (!wait_while_visible(stream, TICKS() + delay * 10u))
            break;
    }

done:
    if (graphics) del_context(graphics);
    if (canvas) dispose(canvas);
    if (image) dispose(image);
    deallocate(delays);
    deallocate(pixels);
    shutdown(token);
unload:
    release_library(dll);
}

enum {
    READER_ALL_STREAMS = 0xfffffffeu, READER_VIDEO = 0xfffffffcu,
    READER_ERROR = 1, READER_EOF = 2, READER_TYPE_CHANGED = 0x20,
    ATTR_GET_U32 = 7, ATTR_GET_U64 = 8, ATTR_SET_U32 = 21, ATTR_SET_GUID = 24,
    READER_SELECTED = 4, READER_CURRENT_TYPE = 6, READER_SET_TYPE = 7,
    READER_SEEK = 8, READER_READ = 9, SAMPLE_DURATION = 37, SAMPLE_BUFFER = 41
};
static const Guid reader_process =
    GUID(0xfb394f3d,0xccf1,0x42ee,0xbb,0xb3,0xf9,0xb8,0x45,0xd5,0x68,0x1d);
static const Guid major =
    GUID(0x48eba18e,0xf8c9,0x4687,0xbf,0x11,0x0a,0x74,0xc9,0xf9,0x6a,0x8f);
static const Guid subtype =
    GUID(0xf7e34c9a,0x42e8,0x4714,0xb7,0x4b,0xcb,0x29,0xd7,0x2c,0x35,0xe5);
static const Guid video =
    GUID(0x73646976,0,0x0010,0x80,0,0,0xaa,0,0x38,0x9b,0x71);
static const Guid rgb32 =
    GUID(22,0,0x0010,0x80,0,0,0xaa,0,0x38,0x9b,0x71);
static const Guid frame_size =
    GUID(0x1652c33d,0xd6b2,0x4012,0xb8,0x34,0x72,0x03,0x08,0x49,0xa3,0x7d);
static const Guid default_stride =
    GUID(0x644b4e48,0x1e02,0x4516,0xb0,0xeb,0xc0,0x1c,0xa9,0xd4,0x9a,0xc6);
static const Guid buffer_2d =
    GUID(0x7dc9d5f9,0x9ed9,0x44ec,0x9b,0xbf,0x06,0x00,0xbb,0x58,0x9f,0xbb);
static const Guid null_guid;

typedef struct {
    Wide type, reserved[3];
    I64 value;
} Position;

_Static_assert(sizeof(Position) == 16, "32-bit PROPVARIANT");

typedef struct {
    U32 width, height;
    int stride;
} VideoLayout;

static int video_layout(void *reader, VideoLayout *layout)
{
    void *type = 0;
    if (COM(reader, READER_CURRENT_TYPE, U32, void **)(reader, READER_VIDEO, &type) < 0)
        return 0;
    U64 size = 0;
    HResult result = COM(type, ATTR_GET_U64, const Guid *, U64 *)(type, &frame_size, &size);
    U32 stride = 0;
    if (COM(type, ATTR_GET_U32, const Guid *, U32 *)(type, &default_stride, &stride) < 0)
        stride = 0;
    drop(type);
    layout->width = size >> 32;
    layout->height = (U32)size;
    // Uncompressed RGB DIBs are bottom-up if the source supplies no stride.
    layout->stride = stride ? (int)stride : -(int)(layout->width * 4);
    return result >= 0 && image_size_ok(layout->width, layout->height);
}

static int valid_stride(int stride, U32 width)
{
    int minimum = width * 4;
    return (stride >= minimum && stride <= 1048576) ||
           (stride <= -minimum && stride >= -1048576);
}

static void publish_sample(MenuVideo *stream, void *sample, const VideoLayout *layout)
{
    void *buffer = 0, *surface = 0;
    if (COM(sample, SAMPLE_BUFFER, void **)(sample, &buffer) < 0)
        return;
    Byte *top = 0;
    U32 width = layout->width, height = layout->height;
    if (COM(buffer, 0, const Guid *, void **)(buffer, &buffer_2d, &surface) >= 0) {
        int pitch = 0;
        if (COM(surface, 3, Byte **, int *)(surface, &top, &pitch) >= 0) {
            if (top && valid_stride(pitch, width))
                publish_frame(stream, top, pitch, width, height, 1);
            COM(surface, 4)(surface);
            goto done;
        }
    }

    int stride = layout->stride;
    U32 length = 0;
    if (valid_stride(stride, width) &&
        COM(buffer, 3, Byte **, U32 *, U32 *)(buffer, &top, 0, &length) >= 0) {
        U32 pitch = stride < 0 ? -stride : stride;
        if (top && (U64)pitch * (height - 1) + width * 4 <= length)
            publish_frame(stream, top + (stride < 0 ? pitch * (height - 1) : 0),
                          stride, width, height, 1);
        COM(buffer, 4)(buffer);
    }
done:
    drop(surface);
    drop(buffer);
}

static U32 milliseconds_between(I64 earlier, I64 later, U32 fallback)
{
    const I64 max_interval = 864000000000LL;
    if (later < earlier || earlier < -max_interval || later > max_interval)
        return fallback;
    return (U32)((double)(later - earlier) * 0.0001);
}

static void video_loop(MenuVideo *stream, void *reader)
{
    VideoLayout layout;
    if (!video_layout(reader, &layout))
        return;
    I64 first = 0, last = 0;
    U32 start = 0, until = 0;
    int started = 0;
    while (menu_wanted(stream)) {
        U32 flags = 0;
        I64 pts = 0;
        void *sample = 0;
        HResult hr = COM(reader, READER_READ, U32,U32,U32 *,U32 *,I64 *,void **)(
            reader, READER_VIDEO, 0, 0, &flags, &pts, &sample);
        if (hr < 0 || (flags & READER_ERROR) ||
            ((flags & READER_TYPE_CHANGED) && !video_layout(reader, &layout))) {
            drop(sample);
            break;
        }
        if (sample) {
            if (!started || pts < last) {
                first = pts;
                start = TICKS();
                started = 1;
            }
            U32 target = start + milliseconds_between(first, pts, 0);
            if (!wait_while_visible(stream, target)) {
                drop(sample);
                break;
            }
            publish_sample(stream, sample, &layout);
            I64 duration = 0;
            COM(sample, SAMPLE_DURATION, I64 *)(sample, &duration);
            U32 hold = milliseconds_between(0, duration, 0);
            if (!hold && pts > last)
                hold = milliseconds_between(last, pts, 0);
            until = target + ((hold && hold <= 1000) ? hold : 33);
            last = pts;
            drop(sample);
        } else if (!(flags & READER_EOF)) {
            SLEEP(1);
        }
        if (flags & READER_EOF) {
            const Position zero = {20, {0, 0, 0}, 0}; // VT_I8, time in 100 ns units.
            if (!started || !wait_while_visible(stream, until) ||
                COM(reader, READER_SEEK, const Guid *, const Position *)(reader, &null_guid, &zero) < 0)
                break;
            started = 0;
        }
    }
}

void play_menu_mp4(MenuVideo *stream, const Wide *path)
{
    Handle mf_platform = system_library(u"mfplat.dll");
    Handle mf_reader_library = system_library(u"mfreadwrite.dll");
    HResult (WIN *startup)(U32, U32) = system_symbol(mf_platform, "MFStartup");
    HResult (WIN *shutdown)(void) = system_symbol(mf_platform, "MFShutdown");
    HResult (WIN *attributes)(void **, U32) = system_symbol(mf_platform, "MFCreateAttributes");
    HResult (WIN *media_type)(void **) = system_symbol(mf_platform, "MFCreateMediaType");
    HResult (WIN *open)(const Wide *, void *, void **) =
        system_symbol(mf_reader_library, "MFCreateSourceReaderFromURL");
    if (!startup || !shutdown || !attributes || !media_type || !open)
        goto unload;
    if (PTR(HResult (WIN *)(void *, U32), 0xbd0bf4)(0, 0) < 0)
        goto unload;
    if (startup(0x00020070, 0) >= 0) {
        void *options = 0, *reader = 0, *type = 0;
        if (attributes(&options, 1) >= 0 &&
            COM(options, ATTR_SET_U32, const Guid *, U32)(options, &reader_process, 1) >= 0 &&
            open(path, options, &reader) >= 0 &&
            COM(reader, READER_SELECTED, U32, int)(reader, READER_ALL_STREAMS, 0) >= 0 &&
            COM(reader, READER_SELECTED, U32, int)(reader, READER_VIDEO, 1) >= 0 &&
            media_type(&type) >= 0 &&
            COM(type, ATTR_SET_GUID, const Guid *, const Guid *)(type, &major, &video) >= 0 &&
            COM(type, ATTR_SET_GUID, const Guid *, const Guid *)(type, &subtype, &rgb32) >= 0 &&
            COM(reader, READER_SET_TYPE, U32, U32 *, void *)(reader, READER_VIDEO, 0, type) >= 0)
            video_loop(stream, reader);
        drop(type);
        drop(reader);
        drop(options);
        shutdown();
    }
    PTR(void (WIN *)(void), 0xbd0be8)();
unload:
    release_library(mf_reader_library);
    release_library(mf_platform);
}
