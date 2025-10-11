import sys

# Debug: Print original arguments
print("Original sys.argv:", sys.argv)

# Filter out invalid arguments that might be added by external sources
valid_args = []
skip_next = False
for i, arg in enumerate(sys.argv):
    if skip_next:
        skip_next = False
        continue
    if arg == '--models-dir':
        print(f"Removing invalid argument: {arg}")
        skip_next = True  # Skip the next argument (the value)
        continue
    valid_args.append(arg)

# Update sys.argv with only valid arguments
sys.argv = valid_args

print("Filtered sys.argv:", sys.argv)

from libretranslate import main

if __name__ == "__main__":
    main()
