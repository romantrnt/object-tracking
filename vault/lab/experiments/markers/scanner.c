/* Thin interface to AprilRobotics 3.4.5. No detector implementation is duplicated. */
#include <stdint.h>
#include <stdlib.h>
#include "apriltag.h"
#include "tag36h11.h"
typedef struct {apriltag_detector_t *d; apriltag_family_t *f;} scanner;
scanner* start_scanner(float decimate,int bits,int minimum) {
    scanner *a=calloc(1,sizeof *a);
    if (!a) return NULL;
    a->d=apriltag_detector_create();
    a->f=tag36h11_create();
    apriltag_detector_add_family_bits(a->d,a->f,bits);
    a->d->quad_decimate=decimate;
    a->d->qtp.min_white_black_diff=minimum;
    return a;
}
int read_tags(scanner* a,uint8_t *data,int width,int height,double *items,int capacity) {
    image_u8_t im={.width=width,.height=height,.stride=width,.buf=data};
    zarray_t *set=apriltag_detector_detect(a->d,&im);
    int count=zarray_size(set);
    for(int i=0;i<count && i<capacity;i++){
        apriltag_detection_t *q=NULL;
        zarray_get(set,i,&q);
        double *v=items+11*i;
        v[0]=q->id;v[1]=q->hamming;v[2]=q->decision_margin;
        for(int j=0;j<4;j++){ v[3+2*j]=q->p[j][0]; v[4+2*j]=q->p[j][1]; }
    }
    apriltag_detections_destroy(set);
    return count;
}
void end_scanner(scanner *a) {
    if(!a)return;
    apriltag_detector_destroy(a->d);
    tag36h11_destroy(a->f);
    free(a);
}
