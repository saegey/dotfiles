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


def dome_shortcut(appearance):
    name = f"Dome {appearance.title()}"
    file_id = str(uuid5(NAMESPACE_URL, f"iphone-dotfiles:{name}:image")).upper()
    image = {
        "WFSerializationType": "WFTextTokenAttachment",
        "Value": {"Type": "ActionOutput", "OutputUUID": file_id, "OutputName": "File"},
    }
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
            action(
                "wallpaper.set",
                WFInput=image,
                WFWallpaperLocation=["Lock Screen", "Home Screen"],
                WFWallpaperShowPreview=False,
                WFWallpaperSmartCrop=False,
                WFWallpaperLegibilityBlur=False,
            ),
            action("appearance", operation="set", style=appearance),
        ],
        "WFWorkflowImportQuestions": [
            {"ActionIndex": 1, "Category": "Parameter", "ParameterKey": "WFSelectedPoster"}
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory for unsigned files")
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    for appearance in ("light", "dark"):
        shortcut = dome_shortcut(appearance)
        with (output / f"{shortcut['WFWorkflowName']}.shortcut").open("wb") as file:
            plistlib.dump(shortcut, file, fmt=plistlib.FMT_BINARY)


if __name__ == "__main__":
    main()
