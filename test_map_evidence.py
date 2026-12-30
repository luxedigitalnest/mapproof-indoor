import copy, math, unittest
from map_evidence import fixture,validate,digest

class EvidenceTests(unittest.TestCase):
    def setUp(self): self.c,self.e=fixture()
    def check_reject(self,reason): self.assertEqual(validate(self.c,self.e)['reason'],reason)
    def test_valid(self):
        r=validate(self.c,self.e); self.assertTrue(r['accepted']); self.assertEqual(r['matched_landmarks'],8); self.assertLess(r['rmse_m'],.04)
    def test_deterministic(self): self.assertEqual(validate(self.c,self.e),validate(self.c,self.e))
    def test_challenge_hash(self): self.e['challenge_hash']='bad'; self.check_reject('challenge_mismatch')
    def test_replay(self): self.assertFalse(validate(self.c,self.e,used_nonces={self.c['nonce']})['accepted'])
    def test_nonce(self): self.e['nonce']='different'; self.check_reject('replay_or_nonce_mismatch')
    def test_coverage(self): self.e['observations']=self.e['observations'][:6]; self.check_reject('insufficient_coverage')
    def test_duplicate(self): self.e['observations'][1]['id']=self.e['observations'][0]['id']; self.check_reject('duplicate_or_unknown_landmark')
    def test_unknown(self): self.e['observations'][0]['id']='fake'; self.check_reject('duplicate_or_unknown_landmark')
    def test_drift(self): self.e['observations'][0]['xy_m'][0]+=1.; self.check_reject('geometry_error')
    def test_invalid_pose(self): self.e['pose']['x_m']=100.; self.check_reject('invalid_pose')
    def test_nan(self): self.e['observations'][1]['xy_m'][0]=float('nan'); self.check_reject('invalid_coordinate')
    def test_bad_shape(self): self.e['observations'][0]['xy_m']=[1]; self.check_reject('malformed_schema')
    def test_bool_coordinate(self): self.e['observations'][0]['xy_m'][0]=True; self.check_reject('invalid_coordinate')
    def test_missing(self): del self.e['pose']; self.check_reject('malformed_schema')
    def test_evidence_tamper_hash(self):
        before=validate(self.c,self.e)['evidence_hash']; self.e['observations'][0]['xy_m'][0]+=.01; self.assertNotEqual(before,validate(self.c,self.e)['evidence_hash'])

if __name__=='__main__': unittest.main()
