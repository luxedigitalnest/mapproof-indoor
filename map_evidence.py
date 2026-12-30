"""Offline indoor-map evidence validator. Synthetic landmarks only; no robot control."""
from __future__ import annotations
import hashlib, json, math, statistics
from dataclasses import dataclass
from typing import Any


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(obj: Any) -> str:
    return hashlib.sha256(canonical(obj)).hexdigest()


@dataclass(frozen=True)
class Policy:
    min_coverage: float = .85
    max_rmse_m: float = .12
    max_error_m: float = .25
    max_shift_m: float = 10.0


def finite_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def validate(challenge, evidence, *, used_nonces=frozenset(), policy=Policy()):
    """Score reference-aligned synthetic room map. Caller must enforce nonce persistence."""
    def fail(reason, **metrics):
        return {'accepted': False, 'reason': reason, **metrics}
    try:
        if evidence['challenge_hash'] != digest(challenge):
            return fail('challenge_mismatch')
        nonce = challenge['nonce']
        if nonce in used_nonces or evidence['nonce'] != nonce:
            return fail('replay_or_nonce_mismatch')
        reference = challenge['landmarks']
        observed = evidence['observations']
        if not isinstance(reference, dict) or not reference or not isinstance(observed, list):
            return fail('malformed_schema')
        if len(observed) > len(reference):
            return fail('duplicate_or_extra_landmarks')
        tx, ty, theta = (evidence['pose'][k] for k in ('x_m', 'y_m', 'theta_rad'))
        if not all(map(finite_number, (tx, ty, theta))) or math.hypot(tx, ty) > policy.max_shift_m or abs(theta) > math.pi:
            return fail('invalid_pose')
        seen=set(); errors=[]
        c,s=math.cos(theta),math.sin(theta)
        for ob in observed:
            label=ob['id']; x,y=ob['xy_m']
            if label in seen or label not in reference:
                return fail('duplicate_or_unknown_landmark')
            if not all(map(finite_number,(x,y))) or max(abs(x),abs(y)) > 100:
                return fail('invalid_coordinate')
            rx,ry=reference[label]
            if not all(map(finite_number,(rx,ry))):
                return fail('invalid_reference')
            gx,gy = c*x-s*y+tx,s*x+c*y+ty
            errors.append(math.hypot(gx-rx,gy-ry)); seen.add(label)
        coverage=len(seen)/len(reference)
        if not errors or coverage < policy.min_coverage:
            return fail('insufficient_coverage', coverage=round(coverage,4))
        rmse=math.sqrt(statistics.fmean(e*e for e in errors)); maximum=max(errors)
        metrics={'coverage':round(coverage,4),'rmse_m':round(rmse,5),'max_error_m':round(maximum,5),'matched_landmarks':len(seen),'challenge_hash':digest(challenge),'evidence_hash':digest(evidence)}
        if rmse > policy.max_rmse_m or maximum > policy.max_error_m:
            return fail('geometry_error',**metrics)
        return {'accepted':True,'reason':'quality_thresholds_met',**metrics}
    except (KeyError, ValueError, TypeError, OverflowError, AttributeError):
        return fail('malformed_schema')


def fixture(noise=0.02, nonce='synthetic-room-001'):
    """Generate labeled synthetic landmarks inside a rectangular building room."""
    ref={f'L{i+1}': [x,y] for i,(x,y) in enumerate([(0,0),(6,0),(6,4),(0,4),(2,0),(4,4),(0,2),(6,2)])}
    ch={'version':1,'nonce':nonce,'landmarks':ref,'data_kind':'synthetic_indoor_floorplan'}
    tx,ty,theta=1.2,.9,.18; c,s=math.cos(theta),math.sin(theta)
    obs=[]
    for i,(label,(x,y)) in enumerate(ref.items()):
        dx,dy=x-tx,y-ty
        obs.append({'id':label,'xy_m':[c*dx+s*dy+noise*(1 if i%2 else -1),-s*dx+c*dy+noise*(1 if i%3 else -1)]})
    ev={'nonce':nonce,'challenge_hash':digest(ch),'pose':{'x_m':tx,'y_m':ty,'theta_rad':theta},'observations':obs}
    return ch,ev

if __name__=='__main__':
    from copy import deepcopy
    ch,ev=fixture(); bad=deepcopy(ev); bad['observations'][0]['xy_m'][0]+=.8
    partial=deepcopy(ev); partial['observations']=partial['observations'][:5]
    duplicate=deepcopy(ev); duplicate['observations'][1]['id']=duplicate['observations'][0]['id']
    results={name:validate(ch,e,used_nonces=used) for name,e,used in [('valid',ev,set()),('drifted',bad,set()),('incomplete',partial,set()),('duplicate',duplicate,set()),('replay',ev,{ch['nonce']})]}
    print(json.dumps(results,indent=2)); assert results['valid']['accepted'] and all(not r['accepted'] for n,r in results.items() if n!='valid')
