/* Geometry adapter for the legacy Kalibr print. See AprilRobotics issue 45 and
   tag36h11.c at 94be783968e5091bcc9972c72c84fd63efce2935.
   The 36 data coordinates and the black edge both move out by one cell.
   The public codewords, Hamming rules and quad detector are unchanged. */
#include "scanner.c"
scanner *grid_scanner(int width) {
    if (width!=1 && width!=2) return NULL;
    scanner *a=calloc(1,sizeof *a);
    if (!a) return NULL;
    a->d=apriltag_detector_create();a->f=tag36h11_create();
    int pad=width-1;
    for (unsigned int i=0;i<a->f->nbits;++i) {
        a->f->bit_x[i]+=pad;
        a->f->bit_y[i]+=pad;
    }
    a->f->width_at_border+=2*pad;
    a->f->total_width+=2*pad;
    apriltag_detector_add_family_bits(a->d,a->f,2);
    a->d->quad_decimate=1;
    a->d->qtp.min_white_black_diff=5;
    return a;
}
