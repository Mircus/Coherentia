import Coherentia.Core
open Coherentia
set_option maxRecDepth 10000
set_option maxHeartbeats 2000000

def m : Model := { initial := [("project", "proposed")], goal := [("project", "approved")], baseCost := 0, evidence := ["board", "finance_v1", "finance_v2", "yield_v1", "yield_v2"], decisions := [{ id := "approve", pre := [("financial", "approved"), ("technical", "approved")], writes := [("project", "approved")], cost := 0, support := [("board", ["board"])] }, { id := "finance", pre := [], writes := [("financial", "approved")], cost := 5, support := [("finance_v1", ["finance_v1"])] }, { id := "finance_recheck", pre := [], writes := [("financial", "approved")], cost := 6, support := [("finance_v2", ["finance_v2"])] }, { id := "technical", pre := [], writes := [("technical", "approved")], cost := 10, support := [("yield_v1", ["yield_v1"])] }, { id := "technical_recheck", pre := [], writes := [("technical", "approved")], cost := 12, support := [("yield_v2", ["yield_v2"])] }], replacements := [("finance", "finance_recheck"), ("technical", "technical_recheck")] }
def c : Context := { id := "PV-v2", accepted := ["board", "finance_v2", "yield_v2"], budget := 25 }
example : checkRepair m c ["technical", "finance", "approve"] ["finance", "technical", "approve"] ["technical_recheck", "finance_recheck", "approve"] ["finance_recheck", "technical_recheck", "approve"] [("finance", "finance_recheck"), ("technical", "technical_recheck")] [0] = true := by decide
