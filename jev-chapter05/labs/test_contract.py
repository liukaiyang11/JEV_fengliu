import math, unittest

def validate_choice(options, probabilities):
    if len(options)<2 or len(set(options))!=len(options): raise ValueError('invalid candidates')
    if set(options)!=set(probabilities): raise ValueError('candidate mismatch')
    if any(isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) or not 0<=v<=1 for v in probabilities.values()): raise ValueError('invalid probability')
    if not math.isclose(sum(probabilities.values()),1,abs_tol=1e-6): raise ValueError('invalid sum')
    return max(options,key=probabilities.get)

def route(options, probabilities, *, authorized=False, calibrated=False, high_risk=False):
    try: winner=validate_choice(options,probabilities)
    except ValueError: return 'invalid_response'
    if not authorized: return 'deny'
    if high_risk or not calibrated: return 'review'
    top=sorted(probabilities.values(),reverse=True)
    return winner if top[0]>=.9 and top[0]-top[1]>=.3 else 'review'

class ContractTests(unittest.TestCase):
    def test_valid(self): self.assertEqual(validate_choice(['a','b'],{'a':.95,'b':.05}),'a')
    def test_missing(self): self.assertRaises(ValueError,validate_choice,['a','b'],{'a':1})
    def test_nan(self): self.assertRaises(ValueError,validate_choice,['a','b'],{'a':float('nan'),'b':0})
    def test_sum(self): self.assertRaises(ValueError,validate_choice,['a','b'],{'a':.9,'b':.9})
    def test_negative(self): self.assertRaises(ValueError,validate_choice,['a','b'],{'a':1.1,'b':-.1})
    def test_denied(self): self.assertEqual(route(['a','b'],{'a':.95,'b':.05}), 'deny')
    def test_uncalibrated(self): self.assertEqual(route(['a','b'],{'a':.95,'b':.05},authorized=True),'review')
    def test_highrisk(self): self.assertEqual(route(['a','b'],{'a':.95,'b':.05},authorized=True,calibrated=True,high_risk=True),'review')
    def test_lowconfidence(self): self.assertEqual(route(['a','b'],{'a':.6,'b':.4},authorized=True,calibrated=True),'review')
    def test_route(self): self.assertEqual(route(['a','b'],{'a':.95,'b':.05},authorized=True,calibrated=True),'a')
    def test_reorder(self): self.assertEqual(validate_choice(['b','a'],{'a':.95,'b':.05}),'a')
if __name__=='__main__': unittest.main(verbosity=2)
