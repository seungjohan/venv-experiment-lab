/* A water jet hitting a flat plate, in Basilisk. Same jet as the E3 lab.
   Units inside: jet radius (3 mm) = 1, jet speed (2 m/s) = 1, water density = 1.
   y is up from the plate; only half is simulated, mirrored at z = 0.
   Run: ./jet ANGLE LEVEL [END_MS] */
#include "grid/octree.h"
#include "navier-stokes/centered.h"
#include "two-phase.h"
#include "navier-stokes/conserving.h"
#include "tension.h"
#include "view.h"

#define MM 3.            // one length unit in mm
#define MS 1.5           // one time unit in ms
#define START (20./MM)   // nozzle to plate along the jet
#define NOZZLE 1.3

double angle = 90., tend = 60./MS, dx_, dy_;
int maxlevel = 7;

u.t[bottom] = dirichlet(0);
u.r[bottom] = dirichlet(0);
u.n[top] = neumann(0);   p[top] = dirichlet(0);   pf[top] = dirichlet(0);
u.n[left] = neumann(0);  p[left] = dirichlet(0);  pf[left] = dirichlet(0);
u.n[right] = neumann(0); p[right] = dirichlet(0); pf[right] = dirichlet(0);
u.n[front] = neumann(0); p[front] = dirichlet(0); pf[front] = dirichlet(0);

#define ALONG(x,y) ((x)*dx_ + (y)*dy_)
#define OFF2(x,y,z) (sq(x) + sq(y) + sq(z) - sq(ALONG(x,y)))
#define INSIDE(x,y,z) (ALONG(x,y) > -START - NOZZLE && ALONG(x,y) < -START && OFF2(x,y,z) < 1.)

scalar f0[];

double speed (double t) { // the lab's ripple: 3%
  double k = 2.*pi/9., s = t;
  return 1. + 0.015*(sin(k*s) + 0.5*sin(1.7*k*s + 1.) + 0.5*sin(0.45*k*s + 2.));
}

int main (int argc, char * argv[]) {
  if (argc > 1) angle = atof (argv[1]);
  if (argc > 2) maxlevel = atoi (argv[2]);
  if (argc > 3) tend = atof (argv[3])/MS;
  dx_ = cos(angle*pi/180.); dy_ = -sin(angle*pi/180.);
  size (64./MM);
  origin (-32./MM, 0, 0);
  init_grid (32);
  rho1 = 1.; rho2 = 1.2/1000.;
  mu1 = 1e-3/(1000.*2.*0.003); mu2 = 1.8e-5/(1000.*2.*0.003);
  f.sigma = 0.06/(1000.*4.*0.003);
  run();
}

/* Share of each cell inside the nozzle. Written out by hand: calling Basilisk's fraction()
   every step adds a new field each time and the run grows slower and slower. */
void nozzle_shape() {
  foreach() {
    double s = ALONG(x,y), d = min(1. - sqrt(max(OFF2(x,y,z), 0.)), min(-START - s, s + START + NOZZLE));
    f0[] = clamp (0.5 + d/Delta, 0., 1.);
  }
}

event init (t = 0) {
  char c[80]; sprintf (c, "check-%g-L%d", angle, maxlevel);
  if (restore (file = c)) { fprintf (stderr, "restarted at %g ms\n", t*MS); return 0; }
  refine (OFF2(x,y,z) < 2. && fabs(ALONG(x,y) + START + NOZZLE/2.) < 1.2 && level < maxlevel);
  nozzle_shape();
  foreach() { f[] = f0[]; u.x[] = f0[]*dx_; u.y[] = f0[]*dy_; }
}

/* Water is pushed out of the nozzle by fixing its content and speed every step. */
event nozzle (i++) {
  nozzle_shape();
  double U = speed(t);
  foreach() if (f0[] > 0.) {
    f[] = max(f[], f0[]);
    u.x[] = f0[]*U*dx_ + (1. - f0[])*u.x[];
    u.y[] = f0[]*U*dy_ + (1. - f0[])*u.y[];
    u.z[] *= 1. - f0[];
  }
}

event adapt (i++) {
  adapt_wavelet ({f,u}, (double[]){0.01, 0.1, 0.1, 0.1}, maxlevel, 4);
}

/* Push on the plate, water flow in the jet, and the water crossing the ring 20-28 mm out. */
event measure (t = 24./MS; t += 1./MS) {
  double push = 0., jetm = 0., jetq = 0., all = 0., h2 = 0., h5 = 0., h10 = 0.;
  foreach_boundary (bottom, reduction(+:push)) push += sq(Delta)*p[];
  foreach (reduction(+:jetm) reduction(+:jetq) reduction(+:all) reduction(+:h2) reduction(+:h5) reduction(+:h10)) {
    double w = f[]*dv(), s = ALONG(x,y), a = u.x[]*dx_ + u.y[]*dy_, R = sqrt(sq(x) + sq(z));
    if (s > -START + 0.5 && s < -START + 1.5 && OFF2(x,y,z) < 4.) { jetq += w*a; jetm += w*a*a; }
    double out = (u.x[]*x + u.z[]*z)/R;
    if (R > 20./MM && R < 28./MM && out > 0.) {
      all += w*out;
      if (y > 2./MM) h2 += w*out;
      if (y > 5./MM) h5 += w*out;
      if (y > 10./MM) h10 += w*out;
    }
  }
  // Theory for push: momentum of the jet, both per half jet.
  printf ("%g,%d,%.1f,%.4f,%.4f,%.4f,%.4f,%.3f,%.3f,%.3f\n", angle, maxlevel, t*MS, push/(pi/2.*(-dy_)),
	  push/(jetm*(-dy_)), jetq/(pi/2.), all/(8./MM)/(pi/2.), 100.*h2/all, 100.*h5/all, 100.*h10/all);
  fflush (stdout);
}

/* A checkpoint every 2 ms: run the same command again to continue after a stop. */
event checkpoint (t += 2./MS) {
  if (t > 0.) { char c[80]; sprintf (c, "check-%g-L%d", angle, maxlevel); dump (c); }
}

event progress (i += 20) {
  fprintf (stderr, "t=%.2f ms i=%d cells=%ld fields=%ld wall=%.0fs\n", t*MS, i, grid->tn, (long) datasize/8, perf.t);
}

event picture (t = {30./MS, 60./MS}) {
  view (fov = 22, camera = "iso", ty = -0.15, width = 1100, height = 800);
  clear(); draw_vof ("f", fc = {0.35,0.6,0.9}); 
  mirror (n = {0,0,1}) draw_vof ("f", fc = {0.35,0.6,0.9});
  char n[80]; sprintf (n, "jet-%g-L%d-%02.0fms.ppm", angle, maxlevel, t*MS); save (n);
}

event end (t = tend) { fprintf (stderr, "done %g ms, %d steps, %.0f s\n", t*MS, i, perf.t); }
