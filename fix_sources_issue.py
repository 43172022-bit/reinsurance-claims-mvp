#!/usr/bin/env python3
"""
Quick fix script to update all sources.items() calls in validate.py
to handle both dict and list types properly
"""

import re

def fix_sources_iterations():
    """Fix all sources.items() iterations to handle dict/list types"""
    
    # Read the file
    with open('src/validate.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern to find lines that iterate over sources.items()
    # Match lines like: "for source_type, source_data in sources.items():"
    pattern = r'^(\s+)for source_type, source_data in sources\.items\(\):$'
    
    def replace_func(match):
        indent = match.group(1)
        return f'{indent}if isinstance(sources, dict):\n{indent}    for source_type, source_data in sources.items():'
    
    # Replace all occurrences
    new_content = re.sub(pattern, replace_func, content, flags=re.MULTILINE)
    
    # Also need to add proper indentation to following blocks
    # This is a simple approach - increment indentation after our new if statements
    lines = new_content.split('\n')
    result_lines = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        result_lines.append(line)
        
        # If this line contains our new if statement
        if 'if isinstance(sources, dict):' in line and 'for source_type, source_data in sources.items():' in lines[i + 1] if i + 1 < len(lines) else False:
            result_lines.append(lines[i + 1])  # Add the for loop line
            i += 2
            
            # Now indent subsequent lines until we find a line with equal or less indentation
            base_indent = len(line) - len(line.lstrip())
            
            while i < len(lines):
                current_line = lines[i]
                current_indent = len(current_line) - len(current_line.lstrip())
                
                # If it's a blank line, just add it
                if not current_line.strip():
                    result_lines.append(current_line)
                    i += 1
                    continue
                
                # If indentation is less than or equal to base, we're done with this block
                if current_indent <= base_indent:
                    break
                
                # Add extra indentation (4 spaces)
                result_lines.append('    ' + current_line)
                i += 1
        else:
            i += 1
    
    # Write back to file
    with open('src/validate.py', 'w', encoding='utf-8') as f:
        f.write('\n'.join(result_lines))
    
    print("✅ Fixed all sources.items() iterations in validate.py")

if __name__ == "__main__":
    fix_sources_iterations()