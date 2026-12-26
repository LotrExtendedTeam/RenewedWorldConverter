import argparse
import json
import sys


def validate_conversions(file_path):
    errors = []

    # Load and validate JSON syntax
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            conversions = json.load(file)

    except (OSError, UnicodeError, json.JSONDecodeError) as e:
        return [f"Unable to read JSON file: {e}"]

    if not isinstance(conversions, dict):
        return ["Root JSON element must be an object"]

    # Validate required sections
    required_sections = [
        "BlockMappings",
        "BlockEntityMappings",
        "Items",
        "Entities"
    ]

    for section in required_sections:
        if section not in conversions:
            errors.append(f"Missing required section: {section}")
        elif not isinstance(conversions[section], dict):
            errors.append(f"{section} must be an object")

    if errors:
        return errors

    # Validate block mappings
    for block_id, mapping in conversions["BlockMappings"].items():

        if mapping is None:
            continue

        if not isinstance(mapping, dict):
            errors.append(
                f"BlockMappings > {block_id}: "
                f"Expected dict or null, "
                f"got {type(mapping).__name__}"
            )
            continue

        # Validate individual block metadata mappings
        for metadata, state in mapping.items():

            path = f"BlockMappings > {block_id} > {metadata}"

            if not isinstance(state, dict):
                errors.append(f"{path}: Expected dict")
                continue

            if not isinstance(state.get("name"), str):
                errors.append(f"{path}: Missing or invalid name")

            # Validate optional block state properties
            if "properties" in state:
                properties = state["properties"]

                if not isinstance(properties, dict):
                    errors.append(
                        f"{path}: Properties must be a dict"
                    )
                else:
                    for key, value in properties.items():
                        if not isinstance(value, str):
                            errors.append(
                                f"{path} > properties > {key}: "
                                f"Expected string, "
                                f"got {type(value).__name__}"
                            )

    # Validate item mappings
    for item_id, mapping in conversions["Items"].items():

        if not isinstance(mapping, list):
            errors.append(
                f"Items > {item_id}: "
                f"Expected list, "
                f"got {type(mapping).__name__}"
            )
            continue

        for index, value in enumerate(mapping):
            if not isinstance(value, str):
                errors.append(
                    f"Items > {item_id} > {index}: "
                    f"Expected string, "
                    f"got {type(value).__name__}"
                )

    # Validate entity and block entity mappings
    for section in ["Entities", "BlockEntityMappings"]:
        for entity_id, mapping in conversions[section].items():
            if not isinstance(mapping, str):
                errors.append(
                    f"{section} > {entity_id}: "
                    f"Expected string, "
                    f"got {type(mapping).__name__}"
                )

    return errors


def main():
    parser = argparse.ArgumentParser(
        description="Validate world converter JSON mappings."
    )

    parser.add_argument(
        "file",
        help="Path to the conversions JSON file"
    )

    args = parser.parse_args()

    print(f"Validating {args.file}...\n")

    errors = validate_conversions(args.file)

    if errors:
        print(f"Validation failed with {len(errors)} error(s):\n")

        for index, error in enumerate(errors, start=1):
            print(f"  {index}. {error}")

        return 1

    print("Validation successful. No errors found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())