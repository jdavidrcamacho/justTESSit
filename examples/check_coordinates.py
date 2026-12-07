"""Check the predicted TESS observations of Pi Mensae without name lookup."""

from justtessit import check_coordinates

for line in check_coordinates(84.291188, -80.469119, name="Pi Mensae"):
    print(line)
