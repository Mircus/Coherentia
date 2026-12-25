import Std

/-! Finite contextual path calculus. Histories and rewrite witnesses are data,
not equalities between distinct lists in Lean's proof-irrelevant Eq. -/
namespace Coherentia
abbrev Facts := List (String × String)
abbrev History := List String

structure Decision where
  id : String
  pre : Facts
  writes : Facts
  cost : Nat
  support : List (String × List String)
  deriving Repr

structure Model where
  initial : Facts
  goal : Facts
  baseCost : Nat
  evidence : List String
  decisions : List Decision
  replacements : List (String × String)
  deriving Repr

structure Context where
  id : String
  accepted : List String
  budget : Nat
  deriving Repr

def unique : List String → Bool
  | [] => true
  | x :: xs => !(xs.contains x) && unique xs

def idsOK (xs : List String) : Bool := unique xs && xs.all (fun x => x != "")
def keys (fs : Facts) : List String := fs.map Prod.fst

def factsOK (fs : Facts) : Bool := idsOK (keys fs) && fs.all (fun p => p.2 != "")
def lookup (fs : Facts) (k : String) : Option String :=
  (fs.find? (fun p => p.1 == k)).map Prod.snd

def satisfies (fs req : Facts) : Bool :=
  req.all (fun p => lookup fs p.1 == some p.2)

def sameFacts (a b : Facts) : Bool := satisfies a b && satisfies b a

def update (fs writes : Facts) : Facts :=
  fs.filter (fun p => !((keys writes).contains p.1)) ++ writes

def Model.find (m : Model) (id : String) : Option Decision :=
  m.decisions.find? (fun d => d.id == id)

def modelOK (m : Model) : Bool :=
  factsOK m.initial && factsOK m.goal && idsOK m.evidence &&
  idsOK (m.decisions.map Decision.id) &&
  m.decisions.all (fun d => factsOK d.pre && factsOK d.writes &&
    idsOK (d.support.map Prod.fst) &&
    d.support.all (fun w => idsOK w.2 && w.2.all (fun e => m.evidence.contains e))) &&
  m.replacements.all (fun p => p.1 != p.2 && (m.find p.1).isSome && (m.find p.2).isSome)

def contextOK (m : Model) (c : Context) : Bool :=
  c.id != "" && idsOK c.accepted && c.accepted.all (fun e => m.evidence.contains e)

def locallySupported (c : Context) (d : Decision) : Bool :=
  d.support.any (fun w => w.2.all (fun e => c.accepted.contains e))

-- The optional context enables evidence checking for every decision. Thus
-- every actual predecessor is also checked; initial facts are stipulated.
def runFrom (m : Model) (ctx : Option Context) (fs : Facts) (n : Nat) :
    History → Option (Facts × Nat)
  | [] => some (fs, n)
  | id :: rest => do
    let d ← m.find id
    if satisfies fs d.pre && (match ctx with
      | none => true
      | some c => locallySupported c d) then
      runFrom m ctx (update fs d.writes) (n + d.cost) rest
    else none

def run (m : Model) (ctx : Option Context) (p : History) : Option (Facts × Nat) :=
  if idsOK p then runFrom m ctx m.initial m.baseCost p else none

def sameObs (a b : Facts × Nat) : Bool := sameFacts a.1 b.1 && a.2 == b.2

def admissible (m : Model) (c : Context) (p : History) : Bool :=
  match run m (some c) p with
  | some (fs, n) => satisfies fs m.goal && decide (n <= c.budget)
  | none => false

def independent (m : Model) (x y : String) : Bool :=
  match m.find x, m.find y with
  | some a, some b =>
    let wa := keys a.writes
    let wb := keys b.writes
    !(wa.any (fun k => (wb ++ keys b.pre).contains k)) &&
    !(wb.any (fun k => (keys a.pre).contains k))
  | _, _ => false

def swapAt (m : Model) : Nat → History → Option History
  | 0, x :: y :: xs => if independent m x y then some (y :: x :: xs) else none
  | n+1, x :: xs => (swapAt m n xs).map (fun ys => x :: ys)
  | _, _ => none

def step (m : Model) (p : History) (i : Nat) : Option History := do
  let q ← swapAt m i p
  let a ← run m none p
  let b ← run m none q
  if sameObs a b then some q else none

def replay (m : Model) (p : History) : List Nat → Option History
  | [] => some p
  | i :: remaining => do
    let q ← step m p i
    replay m q remaining

def checkStructural (m : Model) (p q : History) (swaps : List Nat) : Bool :=
  modelOK m && (match run m none p, run m none q with
  | some a, some b => sameObs a b && replay m p swaps == some q
  | _, _ => false)

def checkCoherence (m : Model) (c : Context) (p q : History) (swaps : List Nat) : Bool :=
  contextOK m c && checkStructural m p q swaps && admissible m c p && admissible m c q

-- Proof-relevant data with a kernel-checkable admissibility obligation.
structure CoherenceWitness (m : Model) (c : Context) (p q : History) where
  swaps : List Nat
  checked : checkCoherence m c p q swaps = true

-- Directed repair is distinct from a reversible coherence witness.
def substitute (m : Model) (p : History) (r : String × String) : Option History :=
  if m.replacements.contains r && p.contains r.1 && !(p.contains r.2) then
    some (p.map (fun x => if x == r.1 then r.2 else x)) else none

def repairReplay (m : Model) (p q : History) : List (String × String) → Option (History × History)
  | [] => some (p,q)
  | r :: rs => do
    let p' ← substitute m p r
    let q' ← substitute m q r
    repairReplay m p' q' rs

def checkRepair (m : Model) (c : Context) (p q p' q' : History)
    (moves : List (String × String)) (swaps : List Nat) : Bool :=
  checkCoherence m c p' q' swaps && repairReplay m p q moves == some (p',q') &&
  (match run m none p, run m none q, run m none p', run m none q' with
  | some a, some b, some a', some b' => sameFacts a.1 a'.1 && sameFacts b.1 b'.1
  | _, _, _, _ => false)

structure RepairWitness (m : Model) (c : Context) (p q p' q' : History) where
  moves : List (String × String)
  swaps : List Nat
  checked : checkRepair m c p q p' q' moves swaps = true

end Coherentia
