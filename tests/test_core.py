import unittest
from pocketpilot import Session, validate_action

class SessionTests(unittest.TestCase):
    def test_pair_and_expire(self):
        t=[0]; s=Session('12345678',lambda:t[0]); token=s.pair('12345678')
        self.assertTrue(s.allowed(token)); self.assertFalse(s.allowed('bad')); self.assertIsNone(s.pair('12345678'))
        t[0]=901; self.assertFalse(s.allowed(token))
    def test_lockout(self):
        s=Session('12345678')
        for _ in range(5): self.assertIsNone(s.pair('wrong'))
        self.assertIsNone(s.pair('12345678'))
    def test_revoke(self):
        s=Session('12345678'); token=s.pair('12345678'); s.revoke(); self.assertFalse(s.allowed(token))

class ActionTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_action({'kind':'tap','x':0.5,'y':1}),('tap',0.5,1))
        self.assertEqual(validate_action({'kind':'text','text':'hello'}),('text','hello'))
        self.assertEqual(validate_action({'kind':'key','key':'enter'}),('key','enter'))
    def test_invalid(self):
        for x in [-1, 1.01, True, float('nan'), '0']:
            with self.assertRaises(ValueError): validate_action({'kind':'tap','x':x,'y':0})
        for d in [{'kind':'exec'},{'kind':'text','text':'\n'},{'kind':'scroll','amount':99},{'kind':'key','key':[]},[]]:
            with self.assertRaises(ValueError): validate_action(d)

if __name__=='__main__': unittest.main()
