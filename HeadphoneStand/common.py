
fn = 50

fillet_r = 8

# post for attaching two peices (base to upgright,
# upright to upgright, or upgright to cap)
peg_w = 25
peg_h = 35

# headphone hanger
tongue_t = 10
tongue_w = 25
arch_di = 120
arch_h = 35
arch_d = 75
arch_t = tongue_t
arch_perch_h = 5

# base that supports uprights consisting of an outer
# ringer, center post, and supports connecting the two
base_d = 150
base_ring_w = 25
base_center_d = 65
base_h = 10
base_brace_w = 15

# uprights with collars for holding headphone hanger
upright_w = 50
upright_h = 225
collar_h = 35
collar_w = upright_w-fillet_r*2
collar_t = tongue_t + (collar_w-tongue_w)/2
collar_support_d = 35

# cap to cover topmost post
cap_t = upright_w-peg_w
cap_h = peg_h + 8
