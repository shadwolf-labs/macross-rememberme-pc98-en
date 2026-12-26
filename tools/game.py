import glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.path.join(ROOT, 'work')
ZIPS = sorted(glob.glob(os.path.join(ROOT, 'Macross 1 - *.zip')))          # one per disk; never written
