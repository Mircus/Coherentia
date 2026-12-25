import Coherentia.Core
open Coherentia
set_option maxRecDepth 10000
set_option maxHeartbeats 2000000

namespace Enterprise
def m : Model := { initial := [("db", "legacy"), ("release", "pending"), ("security", "basic")], goal := [("db", "modern"), ("release", "ready"), ("security", "strong")], baseCost := 20, evidence := ["assessment", "managed_review", "peer_assessment", "release_review", "security_review"], decisions := [{ id := "managed_migrate", pre := [("db", "legacy")], writes := [("db", "modern")], cost := 35, support := [("managed_review", ["managed_review"])] }, { id := "migrate", pre := [("db", "legacy")], writes := [("db", "modern")], cost := 50, support := [("independent", ["peer_assessment"]), ("original", ["assessment"])] }, { id := "release", pre := [("db", "modern"), ("security", "strong")], writes := [("release", "ready")], cost := 0, support := [("release_review", ["release_review"])] }, { id := "security", pre := [("security", "basic")], writes := [("security", "strong")], cost := 40, support := [("security_review", ["security_review"])] }], replacements := [("migrate", "managed_migrate")] }
def old : Context := { id := "original", accepted := ["assessment", "managed_review", "release_review", "security_review"], budget := 120 }
def revised : Context := { id := "revised", accepted := ["managed_review", "release_review", "security_review"], budget := 100 }
def p : History := ["migrate", "security", "release"]
def q : History := ["security", "migrate", "release"]
def w : CoherenceWitness m old p q := ⟨[0], by decide⟩
example : checkStructural m p q [0] = true := by decide
example : checkCoherence m revised p q [0] = false := by decide
example : checkCoherence m old p q [] = false := by decide
example : checkCoherence m old p q [1] = false := by decide
def repairedP : History := ["managed_migrate", "security", "release"]
def repairedQ : History := ["security", "managed_migrate", "release"]
def r : RepairWitness m revised p q repairedP repairedQ := ⟨[("migrate", "managed_migrate")], [0], by decide⟩
example : checkRepair m revised p q repairedP repairedQ [] [0] = false := by decide
end Enterprise

namespace PV
def m : Model := { initial := [("project", "proposed")], goal := [("project", "approved")], baseCost := 0, evidence := ["board", "finance_v1", "finance_v2", "yield_v1", "yield_v2"], decisions := [{ id := "approve", pre := [("financial", "approved"), ("technical", "approved")], writes := [("project", "approved")], cost := 0, support := [("board", ["board"])] }, { id := "finance", pre := [], writes := [("financial", "approved")], cost := 5, support := [("finance_v1", ["finance_v1"])] }, { id := "finance_recheck", pre := [], writes := [("financial", "approved")], cost := 6, support := [("finance_v2", ["finance_v2"])] }, { id := "technical", pre := [], writes := [("technical", "approved")], cost := 10, support := [("yield_v1", ["yield_v1"])] }, { id := "technical_recheck", pre := [], writes := [("technical", "approved")], cost := 12, support := [("yield_v2", ["yield_v2"])] }], replacements := [("finance", "finance_recheck"), ("technical", "technical_recheck")] }
def old : Context := { id := "PV-v1", accepted := ["board", "finance_v1", "yield_v1"], budget := 25 }
def revised : Context := { id := "PV-v2", accepted := ["board", "finance_v2", "yield_v2"], budget := 25 }
def p : History := ["technical", "finance", "approve"]
def q : History := ["finance", "technical", "approve"]
def w : CoherenceWitness m old p q := ⟨[0], by decide⟩
example : checkStructural m p q [0] = true := by decide
example : checkCoherence m revised p q [0] = false := by decide
example : checkCoherence m old p q [] = false := by decide
example : checkCoherence m old p q [1] = false := by decide
def repairedP : History := ["technical_recheck", "finance_recheck", "approve"]
def repairedQ : History := ["finance_recheck", "technical_recheck", "approve"]
def r : RepairWitness m revised p q repairedP repairedQ := ⟨[("finance", "finance_recheck"), ("technical", "technical_recheck")], [0], by decide⟩
example : checkRepair m revised p q repairedP repairedQ [] [0] = false := by decide
end PV
