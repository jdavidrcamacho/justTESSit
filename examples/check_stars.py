"""Check TESS observability for a list of stars and one individual star."""

from pathlib import Path

from justtessit import check_list, check_star

EXAMPLE_DIR = Path(__file__).parent
OUTPUT_DIR = EXAMPLE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# Check five target names listed in a text file. Name resolution uses the
# external CDS Sesame service.
results = check_list(
    EXAMPLE_DIR / "list_of_stars.txt",
    savefile=OUTPUT_DIR / "star_observations.txt",
)
print("Targets from list_of_stars.txt:\n")
print("\n\n".join(results))

# Check one individual target. The historical example used the misspelling
# "Glise581"; the canonical name is "Gliese 581".
result = check_star("Gliese 581")
print("\nIndividual target:\n")
print("\n".join(result))
