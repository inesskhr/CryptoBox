import unittest
from enquete import dechiffrer, MESSAGE
class TestEnquete(unittest.TestCase):
    def test_vigenere(self):
        self.assertEqual(dechiffrer('LXFOPVEFRNHR', 'LEMON'), 'ATTACKATDAWN')
    def test_message(self):
        self.assertTrue(dechiffrer(MESSAGE, 'CYPRES').endswith('LE CODE EST GOYAVE.'))
if __name__ == '__main__':
    unittest.main()
