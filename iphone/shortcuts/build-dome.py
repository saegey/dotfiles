"""Build the two unsigned Dome shortcuts. Sign them with Shortcuts on macOS."""

import argparse
import plistlib
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5


def action(identifier, **parameters):
    return {
        "WFWorkflowActionIdentifier": f"is.workflow.actions.{identifier}",
        "WFWorkflowActionParameters": parameters,
    }


POSTER_PROVIDER = "com.apple.PhotosUIPrivate.PhotosPosterProvider"


def dome_shortcut(appearance, poster=None):
    name = f"Dome {appearance.title()}"
    file_id = str(uuid5(NAMESPACE_URL, f"iphone-dotfiles:{name}:image")).upper()
    image = {
        "WFSerializationType": "WFTextTokenAttachment",
        "Value": {"Type": "ActionOutput", "OutputUUID": file_id, "OutputName": "File"},
    }
    wallpaper = {
        "WFInput": image,
        "WFWallpaperLocation": ["Lock Screen", "Home Screen"],
        "WFWallpaperShowPreview": False,
        "WFWallpaperSmartCrop": False,
        "WFWallpaperLegibilityBlur": False,
    }
    questions = [{"ActionIndex": 1, "Category": "Parameter", "ParameterKey": "WFSelectedPoster"}]
    if poster:
        # A poster ID is per device: it comes from the phone's log or a synced shortcut.
        uuid, _, label = poster.partition(":")
        wallpaper["WFSelectedPoster"] = {
            "UUID": uuid.upper(),
            "name": label or "Wallpaper",
            "providerBundleIdentifier": POSTER_PROVIDER,
        }
        questions = []
    return {
        "WFWorkflowName": name,
        "WFWorkflowClientVersion": "5114.0.8.3",
        "WFWorkflowMinimumClientVersion": 900,
        "WFWorkflowMinimumClientVersionString": "900",
        "WFWorkflowIcon": {
            "WFWorkflowIconStartColor": 431817727,
            "WFWorkflowIconGlyphNumber": 61440,
        },
        "WFWorkflowTypes": [],
        "WFWorkflowHasShortcutInputVariables": False,
        "WFWorkflowInputContentItemClasses": [],
        "WFWorkflowOutputContentItemClasses": [],
        "WFWorkflowHasOutputFallback": False,
        "WFQuickActionSurfaces": [],
        "WFWorkflowActions": [
            action(
                "documentpicker.open",
                UUID=file_id,
                WFGetFilePath=f"Dome/Dome-{appearance}.jpg",
                WFFileErrorIfNotFound=True,
            ),
            action("wallpaper.set", **wallpaper),
            action("appearance", operation="set", style=appearance),
        ],
        "WFWorkflowImportQuestions": questions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory for unsigned files")
    parser.add_argument(
        "--poster",
        metavar="UUID[:NAME]",
        help="Photos wallpaper to update, instead of asking on import",
    )
    parser.add_argument("--only", choices=("light", "dark"), help="build one shortcut")
    args = parser.parse_args()
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    for appearance in (args.only,) if args.only else ("light", "dark"):
        shortcut = dome_shortcut(appearance, args.poster)
        with (output / f"{shortcut['WFWorkflowName']}.shortcut").open("wb") as file:
            plistlib.dump(shortcut, file, fmt=plistlib.FMT_BINARY)


if __name__ == "__main__":
    main()
