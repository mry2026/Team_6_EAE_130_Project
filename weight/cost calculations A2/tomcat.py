# F-14B Tomcat

# Given/assumed aircraft parameters (dictionary)
tomcat = {
    "name": "F-14B Tomcat",        # aircraft name
    "mtow": 74349,                 # W0 = maximum takeoff weight (lbm)
    "empty_weight": 41780,         # published empty weight (lbm) used to compare to our estimate
    "wing_area": 565,              # wing planform area S (ft^2)
    "span_for_AR": 64.1,           # wing span b (ft) used for AR calculation (unswept span)
    "max_thrust": 56400,           # total max engine thrust T (lbf)
    "max_speed_ktas": 1340,        # maximum speed Vmax (KTAS) because lecture says use KTAS in the CER
    "production_qty": 500,         # Q = production run size
    "payload_cap": 13000           # assumed payload weight (lbm) for mass balance
}

# Basic geometry/performance checks (so we can compare to the spreadsheet numbers)

W0 = tomcat["mtow"]                # W0 = takeoff gross weight (lbm)
S  = tomcat["wing_area"]           # S = wing area (ft^2)
b  = tomcat["span_for_AR"]         # b = wingspan used for aspect ratio (ft)
T  = tomcat["max_thrust"]          # T = total thrust (lbf)

WS = W0 / S                        # Wing loading W/S (lbm/ft^2). Higher W/S=higher stall speed=smaller wing
AR = (b**2) / S                    # Aspect ratio AR = b^2/S (dimensionless). Higher AR=longer/skinnier wing
TW = T / W0                        # Thrust-to-weight ratio T/W0 (dimensionless). Higher T/W=better acceleration/climb

print(f"Wing Loading (MTOW/S) = {WS:.2f} lbm/ft^2")      # shows how heavy the aircraft is per wing area
print(f"Aspect Ratio (b^2/S)  = {AR:.3f}")              # shows how slender the wing is
print(f"Thrust-to-Weight      = {TW:.3f}")              # shows thrust relative to weight

# Weight estimate (first-order regression)
# Lecture We/W0 = A * (W0^C) * Kvs
# A and C depend on aircraft class
# Kvs is a correction factor for variable-sweep wings (Tomcat has variable sweep)

A   = 2.34                         # regression constant A for jet fighters (from lecture slide)
C   = -0.13                        # regression exponent C for jet fighters (from lecture slide)
Kvs = 1.04                         # variable-sweep correction factor (from lecture slide)

We_frac = A * (W0**C) * Kvs        # computes empty-weight fraction We/W0 (dimensionless)
We_est  = We_frac * W0             # converts fraction into estimated empty weight We_est (lbm)

# Fuel estimate
# W0 = We + Wf + Wpayload -> Wf = W0 - We - Wpayload
Wpay   = tomcat["payload_cap"]      # payload weight assumption (lbm)
Wf_est = W0 - We_est - Wpay         # estimated fuel weight (lbm)
ff_est = Wf_est / W0                # fuel fraction Wf/W0 (dimensionless)

print("\nWeight (1st-order)")                                  # just a header
print(f"  Empty fraction We/W0 = {We_frac:.3f}")               # predicted empty fraction
print(f"  Empty weight We_est  = {We_est:.0f} lbm")             # predicted empty weight
print(f"  Empty weight (pub)   = {tomcat['empty_weight']} lbm") # published empty weight
print(f"  Fuel weight Wf_est   = {Wf_est:.0f} lbm")             # fuel weight from mass balance
print(f"  Fuel fraction Wf/W0  = {ff_est:.3f}")                # fuel fraction

# Cost estimate (first-order Cost Estimating Relationships (CERs) from lecture)
# Lecture CERs:
#   CENG  = engineering labor cost
#   CTOOL = tooling cost
#   CMFG  = manufacturing labor cost
#   CDEV  = development support cost
#   CFT   = flight test cost

#   W_airframe: lecture says airframe structural weight is about 40–50% of empty weight
#   Vmax in KTAS
#   Q is production quantity (Q = 500)
#   Qproto is number of prototypes used in development (assume 10?)
#   Multiplying by hourly labor rates ($/hr) converts to dollars
#   CPI scales costs to 2026 dollars (inflation factor)

W_airframe = 0.45 * We_est          # assume airframe weight is 45% of empty weight
Vmax = tomcat["max_speed_ktas"]     # Vmax (KTAS)
Q    = tomcat["production_qty"]     # total production run 
Qm   = Q                            # manufacturing quantity term (lecture says Qm ~ Q)
Qproto = 10                         # prototype count used for development + flight test

# Adjustment/scaling factors
FCert  = 1.0                        # certification factor (1.0 for military)
FCF    = 1.0                        # configuration factor (baseline)
FComp  = 1.05                       # composite factor (I said it would be slightly >1 because ours would be more expensive due to composites)
FPress = 1.0                        # pressurization factor (baseline)
FHyE   = 1.2                        # "high-end" technology factor (ours will be a new advanced design so that tends to cost more)
FTaper = 1.0                        # wing taper factor (baseline)
CPI    = 1.08                       # inflation/price index to convert base-year costs to 2026 dollars (I googled and found 1.08?)

# Hourly labor rates ($/hr)
# CERs scale "labor effort" and the hourly rate turns that effort into dollars.
RENG  = 120                         # engineering labor rate ($/hr) (assumption)
RTOOL = 110                         # tooling labor rate ($/hr) (assumption)
RMFG  = 100                         # manufacturing labor rate ($/hr) (assumption)

# Cost Estimating Relationships (CERs)
# Cost ~ W^a * V^b * Q^c * (factors)
# The exponents and coefficients come from lecture
CENG  = 0.083    * (W_airframe**0.791) * (Vmax**1.521)  * (Q**0.183) * FCert * FCF * FComp * FPress * FHyE * RENG  * CPI
CTOOL = 2.1036   * (W_airframe**0.764) * (Vmax**0.899)  * (Q**0.178) * (Qm**0.066) * FTaper * FCF * FComp * FPress * FHyE * RTOOL * CPI
CMFG  = 20.2588  * (W_airframe**0.74)  * (Vmax**0.543)  * (Q**0.524) * FCert * FCF * FComp * FHyE * RMFG * CPI
CDEV  = 0.06458  * (W_airframe**0.873) * (Vmax**1.89)   * (Qproto**0.346) * FCert * FCF * FComp * FPress * FHyE * CPI
CFT   = 0.009646 * (W_airframe**1.16)  * (Vmax**1.3718) * (Qproto**1.281) * FCert * FHyE * CPI

# RDT&E = Research, Development, Test, and Evaluation
# In the lecture RDT&E typically includes engineering + development support + flight test (+ tooling)
RDTE = CENG + CTOOL + CDEV + CFT     # total non-recurring program cost (dollars)

# Unit cost estimate for a 500-aircraft run (average recurring cost per aircraft):(manufacturing+tooling)/Q
unit_cost = (CMFG + CTOOL) / Q       # dollars per aircraft

print("\nCost (1st-order, 2026 USD via CPI + assumed hourly rates)")
print(f"  RDT&E total        = ${RDTE/1e9:.2f} B")            # convert dollars -> billions
print(f"  Unit cost (Q=500)   = ${unit_cost/1e6:.2f} M each")  # convert dollars -> millions