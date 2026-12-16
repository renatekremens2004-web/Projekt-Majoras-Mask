// The regular pose pool holds 32 x 49 joint matrices. During the brood
// phase only four spaced walking poses are needed by the mother. Reuse
// the remaining space for the whole brood, without allocating 24 actors.
enum { BROOD=11, HATCH=26, SECOND=142, COUNT=24, BROOD_BANK=0x3000, BROOD_TEXT=0x3b00, NEST=0x1400 };
typedef struct {
 float x,y,z,dx,dz,lift;
 int age,leap,frame;
 u8 cyl[76];
} Young;
typedef struct { Young child[COUNT]; u32 mtx[2][COUNT][16]; } Nest;
_Static_assert(NEST+sizeof(Nest)<=BROOD_BANK,"brood pool");
_Static_assert(4*49*24<=NEST,"maternal gait");
_Static_assert(sizeof(Data)==188,"actor data ABI");
_Static_assert(__builtin_offsetof(State,hatched)==0x88,"capture telemetry offset");
_Static_assert(sizeof(Young)==112,"independent cylinder stride");
