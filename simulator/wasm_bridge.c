// SPDX-License-Identifier: MIT
// Browser bridge for the RadioFoundry host UI simulator.
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "sim/ui_sim.h"
#include "ui/gfx.h"
static uint8_t pixels[240*320*4];
static char error[256];
int vk_reset(void){
 const sim_geom_t *g=sim_geom_find("240x320i10x5");
 if(!g)return 0;
 sim_reset(g,SIM_MAP_K);
 error[0]=0;
 return 1;
}
int vk_key(const char *token){
 if(!token||strlen(token)>200)return 0;
 error[0]=0;
 return sim_run(token,error,sizeof error);
}
const char *vk_error(void){return error;}
const uint8_t *vk_frame(void){
 memset(pixels,0,sizeof pixels);
 for(int y=0;y<320;y++)for(int x=0;x<240;x++){
  uint8_t *p=pixels+4*(y*240+x);p[3]=255;
  if(x<10||x>=230||y<5||y>=315)continue;
  if(x-10>=gfx_width()||y-5>=gfx_height())continue;
  uint16_t col=gfx_get_pixel(x-10,y-5);
  p[0]=((col>>11)&31)*255/31;p[1]=((col>>5)&63)*255/63;p[2]=(col&31)*255/31;
 }
 return pixels;
}
