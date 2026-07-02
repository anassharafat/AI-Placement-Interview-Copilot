import os

def protect_all_pages():
    pages_dir = "c:/Users/Anas/Desktop/5 DAY AI AGENT PROJECTS/pages"
    if not os.path.exists(pages_dir):
        print("Pages directory does not exist.")
        return
        
    files = [f for f in os.listdir(pages_dir) if f.endswith(".py")]
    
    for filename in files:
        filepath = os.path.join(pages_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        if "check_auth" not in content:
            lines = content.splitlines()
            new_lines = []
            inserted = False
            
            for line in lines:
                new_lines.append(line)
                # Find st.set_page_config and inject immediately after it
                if "st.set_page_config" in line and not inserted:
                    new_lines.append("from utils.auth import check_auth")
                    new_lines.append("check_auth()")
                    inserted = True
            
            if inserted:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write("\n".join(new_lines) + "\n")
                print(f"[OK] Success: Protected {filename}")
            else:
                print(f"[WARN] Warning: Could not find st.set_page_config in {filename}")
        else:
            print(f"[INFO] Info: {filename} already has check_auth filter.")

if __name__ == "__main__":
    protect_all_pages()
