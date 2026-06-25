"""Legacy webcam entry point.

The maintained application runs through ``backend.server``. Keeping this module
as an explicit notice prevents the old, insecure email implementation from being
run accidentally.
"""


def main():
    raise SystemExit(
        "This legacy webcam script has been retired. "
        "Start the maintained API with: uvicorn backend.server:app --reload"
    )


if __name__ == "__main__":
    main()
