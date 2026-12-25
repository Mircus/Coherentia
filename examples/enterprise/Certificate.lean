import Coherentia.Core
open Coherentia
set_option maxRecDepth 10000
set_option maxHeartbeats 2000000

def m : Model := { initial := [("db", "legacy"), ("release", "pending"), ("security", "basic")], goal := [("db", "modern"), ("release", "ready"), ("security", "strong")], baseCost := 20, evidence := ["assessment", "managed_review", "peer_assessment", "release_review", "security_review"], decisions := [{ id := "managed_migrate", pre := [("db", "legacy")], writes := [("db", "modern")], cost := 35, support := [("managed_review", ["managed_review"])] }, { id := "migrate", pre := [("db", "legacy")], writes := [("db", "modern")], cost := 50, support := [("independent", ["peer_assessment"]), ("original", ["assessment"])] }, { id := "release", pre := [("db", "modern"), ("security", "strong")], writes := [("release", "ready")], cost := 0, support := [("release_review", ["release_review"])] }, { id := "security", pre := [("security", "basic")], writes := [("security", "strong")], cost := 40, support := [("security_review", ["security_review"])] }], replacements := [("migrate", "managed_migrate")] }
def c : Context := { id := "revised", accepted := ["managed_review", "release_review", "security_review"], budget := 100 }
example : checkRepair m c ["migrate", "security", "release"] ["security", "migrate", "release"] ["managed_migrate", "security", "release"] ["security", "managed_migrate", "release"] [("migrate", "managed_migrate")] [0] = true := by decide
