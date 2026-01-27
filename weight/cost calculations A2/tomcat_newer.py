import numpy as np
import matplotlib.pyplot as plt

num_pilot = 1
num_crew = 1
num_crew = num_pilot + num_crew
avg_wt_person = 200  # lbm per person (includes gear)

W_crew = num_crew * avg_wt_person
print(f"Crew Weight (W_crew): {W_crew} lbm")

W_avionics = 5000       # lbm
W_externalstore = 15000 # lbm
W_payload = W_crew + W_avionics + W_externalstore
print(f"Payload Weight (W_payload): {W_payload} lbm")

# Flight Conditions
L_D_max = 24     # assume this L/D based on wetted aspect ratio of 2.56 for this design based on the 
L_D = 0.94 * L_D_max
R = 1000       # nmi
E = 20 / 60    # hr
c = 1.94       # I selected the F-135 Pratt and Whitney engine for this specific fuel efficiency (lb/(lbf·hr))
Ma = 2.0       # Mach
a = 589.29     # knots, speed of sound
V = Ma * a     # knots
print(f"Cruise Speed (V): {round(V)} knots")

# Cruise fuel fraction
W3_W2 = np.exp((-R * c) / (V * L_D))
print(f"Cruise Fuel Fraction (W3/W2): {W3_W2:.3f}")

# Loiter/descent fuel fraction
W4_W3 = np.exp((-E * c) / L_D)
print(f"Loiter Fuel Fraction (W4/W3): {W4_W3:.3f}")

# Other mission fractions
W1_W0 = 0.97
W2_W1 = 0.985
W5_W4 = 0.995

# Final fuel fraction
W5_W0 = W5_W4 * W4_W3 * W3_W2 * W2_W1 * W1_W0
Wf_W0 = (1 - W5_W0) * 1.06  # total fuel fraction
print(f"Final Fuel Fraction (W5/W0): {W5_W0:.3f}")
print(f"Total Fuel Fraction (Wf/W0): {Wf_W0:.3f}")


# Takeoff Weight Iteration
W0 = 80000          # initial guess (lb)
W0_history = []
err = 1e-6
delta = 2 * err

# Regression constants
A = 2.34          # for jet fighters
C = -0.13
Kvs = 1.04        # variable-sweep correction factor

while delta > err:
    W0_history.append(W0)
    We_W0 = A * (W0**C) * Kvs         # empty weight fraction
    W0_new = (W_crew + W_payload) / (1 - Wf_W0 - We_W0)
    delta = abs(W0_new - W0) / abs(W0_new)
    W0 = W0_new

W0_history = np.array(W0_history)
We = We_W0 * W0

print(f"\nEmpty Weight (We): {round(We)} lbm")
print(f"Empty Weight Fraction (We/W0): {We/W0:.3f}")
print(f"Takeoff Gross Weight (W0): {round(W0)} lbm")

#  Cost Estimation (CERs)
# Airframe weight estimate
W_airframe = 0.45 * We  # 45% of empty weight
Vmax = V
Q = 500          # production quantity
Qm = Q
Qproto = 10      # prototypes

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
RENG  = 160.976                         # engineering labor rate ($/hr) (assumption)
RTOOL = 174.958                         # tooling labor rate ($/hr) (assumption)
RMFG  = 140.216                         # manufacturing labor rate ($/hr) (assumption)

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

# Convergence Plot
plt.figure(figsize=(8,5))
plt.title('Takeoff Weight Convergence')
plt.xlabel("Iteration")
plt.ylabel("W0 (lbm)")
plt.plot(W0_history, label='W0', linestyle='-', linewidth=2, marker=None)
plt.grid(True)
plt.legend(loc='best')
plt.tight_layout()
plt.show()


