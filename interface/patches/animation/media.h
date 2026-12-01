#ifndef MENU_MEDIA_H
#define MENU_MEDIA_H

typedef unsigned char Byte;
typedef unsigned short Wide;
typedef unsigned int U32;
typedef int HResult;
typedef unsigned long long U64;
typedef long long I64;
typedef void *Handle;

#define WIN __attribute__((stdcall))
#define THISCALL __attribute__((thiscall))
#define PTR(type, addr) (*(__typeof__((type)0) *)(addr))
#define COM(object, slot, ...) ((HResult (WIN *)(void *, ##__VA_ARGS__))(*(void ***)(object))[slot])
#define TICKS() (PTR(U32 (WIN *)(void), 0xbd02a0)())
#define SLEEP(ms) (PTR(void (WIN *)(U32), 0xbd03b4)(ms))

typedef struct {
    U32 a;
    Wide b, c;
    Byte d[8];
} Guid;

_Static_assert(sizeof(Guid) == 16, "GUID");
#define GUID(a, b, c, ...) {a, b, c, {__VA_ARGS__}}

static inline void drop(void *object)
{
    if (object)
        COM(object, 2)(object);
}

static inline void *allocate(U32 bytes)
{
    return PTR(void *(WIN *)(void *, U32, U32, U32), 0xbd01e4)(0, bytes, 0x3000, 4);
}

static inline void deallocate(void *ptr)
{
    if (ptr)
        PTR(int (WIN *)(void *, U32, U32), 0xbd01e0)(ptr, 0, 0x8000);
}

static inline void *system_symbol(Handle dll, const char *name)
{
    return dll ? PTR(void *(WIN *)(Handle, const char *), 0xbd018c)(dll, name) : 0;
}

static inline Handle system_library(const Wide *name)
{
    Handle kernel = PTR(Handle (WIN *)(const char *), 0xbd0134)("kernel32.dll");
    Handle (WIN *load)(const Wide *, Handle, U32) = system_symbol(kernel, "LoadLibraryExW");
    return load ? load(name, 0, 0x800) : 0;
}

static inline void release_library(Handle dll)
{
    if (dll)
        PTR(int (WIN *)(Handle), 0xbd01f0)(dll);
}

static inline int image_size_ok(U32 width, U32 height)
{
    return width > 0 && height > 0 && width <= 4096 && height <= 4096;
}

static inline void copy_pixels(void *dst, const void *src, U32 count)
{
    __asm__ volatile ("rep movsl" : "+D"(dst), "+S"(src), "+c"(count) : : "memory");
}

typedef struct {
    Byte *pixels;
    U32 width, height, revision;
} MenuFrame;

typedef struct MenuVideo MenuVideo;
int menu_wanted(const MenuVideo *video);
int wait_while_visible(const MenuVideo *video, U32 deadline);
void publish_frame(MenuVideo *video, const Byte *top, int stride, U32 width, U32 height, int opaque);
void play_menu_gif(MenuVideo *video, const Wide *path);
void play_menu_mp4(MenuVideo *video, const Wide *path);
#endif
