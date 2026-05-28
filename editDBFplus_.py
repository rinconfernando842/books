###
### editDBFplus.py
### Autores: Javier Garcia and Gianfranco Poppitti
###
import dbf
import os

# ANSI Escape Codes for Colors
YELLOW = "\033[33m"
CYAN = "\033[36m"
RESET = "\033[0m"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_dbf_files():
    """Finds .dbf files using os.listdir instead of glob."""
    all_entries = os.listdir('.')
    dbf_files = [f for f in all_entries if f.lower().endswith('.dbf')]
    return dbf_files

def select_file():
    """Prompts the user to choose a DBF file from the directory, splitting into two columns if > 21."""
    files = get_dbf_files()
    
    if not files:
        print("No .dbf files found in the current folder.")
        return None

    while True:
        clear_screen()
        print("--- Available VFP6 DBF Files ---")
        
        num_files = len(files)
        
        if num_files <= 21:
            # Single column display (in standard color or yellow if you prefer, keeping standard here)
            for i, file in enumerate(files, 1):
                print(f"{i}. {file}")
            print("-" * 32)
        else:
            # Two columns display (Ceil division to give column 1 equal or more items)
            mid = (num_files + 1) // 2
            
            for i in range(mid):
                # Column 1 (Yellow)
                col1_idx = i
                col1_text = f"{col1_idx + 1}. {files[col1_idx]}"
                # Format the text with 35 character padding before injecting color codes,
                # otherwise the padding counts the invisible ANSI characters.
                col1_formatted = f"{col1_text:<35}"
                
                # Column 2 (Cyan)
                col2_idx = i + mid
                if col2_idx < num_files:
                    col2_text = f"{col2_idx + 1}. {files[col2_idx]}"
                    print(f"{YELLOW}{col1_formatted}{CYAN}{col2_text}{RESET}")
                else:
                    # No matching item for column 2 in this row
                    print(f"{YELLOW}{col1_text}{RESET}")
            print("-" * 70)
        
        choice = input("Select a file number (or 'Q' to quit): ").strip().upper()
        
        if choice == 'Q':
            return None
        
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(files):
                return files[idx]
        
        input("Invalid selection. Press Enter to try again.")

def edit_dbf_terminal(file_path):
    try:
        # Open the VFP6 table
        table = dbf.Table(file_path)
        table.open(mode=dbf.READ_WRITE)
        
        if len(table) == 0:
            print(f"\n{file_path} is empty. Adding a blank record...")
            with table:
                table.append({})
        
        record = table[0]

        while True:
            clear_screen()
            print(f"--- Editing File: {file_path} ---")
            print("Type a Line # (1-20), 'B' for file list, or 'Q' to quit.")
            print("-" * 60)

            # Display the 20 lines
            for i in range(1, 21):
                field_name = f"line{i}"
                try:
                    # Fetching field value
                    content = getattr(record, field_name).strip()
                    print(f"{i:2d}: {content}")
                except AttributeError:
                    print(f"{i:2d}: [Field '{field_name}' not found]")

            print("-" * 60)
            choice = input("\nCommand: ").strip().upper()

            if choice == 'Q':
                table.close()
                return False
            
            if choice == 'B':
                table.close()
                return True
            
            if choice.isdigit():
                idx = int(choice)
                if 1 <= idx <= 20:
                    field_to_edit = f"line{idx}"
                    new_val = input(f"New text for {field_to_edit} (79 char max): ")
                    
                    # Update the record with FoxPro-style locking
                    with record:
                        try:
                            setattr(record, field_to_edit, new_val[:79])
                        except AttributeError:
                            input(f"Error: Field '{field_to_edit}' does not exist.")
                else:
                    input("Number must be between 1 and 20. Press Enter.")
            else:
                input("Invalid input. Press Enter.")

    except Exception as e:
        print(f"An error occurred: {e}")
        input("Press Enter to return to menu...")
        return True

if __name__ == "__main__":
    while True:
        selected_file = select_file()
        if not selected_file:
            print("Exiting.")
            break
        
        should_continue = edit_dbf_terminal(selected_file)
        if not should_continue:
            print("Exiting.")
            break