from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from pydantic import BaseModel, Field, ValidationError
from typing import List, Optional
import json
import os
import shutil
import io
import unittest
from unittest.mock import patch

FILEPATH = 'structured_restaurant_data.json'
BACKUP_PATH = 'structured_restaurant_data.json.bak'
EXAMPLE_RESTAURANT_PARAGRAPH = 'Down in **Santa Monica**, **Mar de Cortez** serves as a **sun-drenched**, **casual taqueria** specializing in **Baja-style seafood**. With a **4.2/5** rating, it captures the salt-air energy of the coast through its signature beer-battered snapper tacos and zesty octopus ceviche, making it a premier spot for open-air dining near the pier. Price range: '
EXAMPLE_OUTPUT = """
    {{
    "name": "Mar de Cortez",
    "location": "Santa Monica",
    "type": "casual taqueria",
    "food_style": "Baja-style seafood",
    "rating": 4.2,
    "price_range": 1,
    "signatures": [
        "beer-battered snapper tacos",
        "zesty octopus ceviche"
    ],
    "vibe": "salt-air energy",
    "environment": "a premier sun-drenched spot for open-air dining near the pier."
    "shortcomings": []
    }}
"""

# Validation
### 3.1. Define the schema
class Restaurant(BaseModel):
    name: str = None
    location: str = None
    type: str = None
    food_style: str = None
    rating: Optional[float] = None
    price_range: Optional[int] = None
    signatures: List[str] = Field(default_factory=list)
    vibe: Optional[str] = None
    environment: str = None
    shortcomings: List[str] = Field(default_factory=list)

## Exercise 1: Integrate the LLM model from Lesson 1

#You will need the LLMs you defined in lesson 1 to structure new restaurant paragraph inputs. In addition to these functions, you will need to implement a new function `new_data_entry_process(paragraph, itemId)`, which takes inputs:

#-   `paragraph`: the new restaurant paragraph;
    
#-   `itemId`: the ID of this new item.
    

#This new function combines and uses the generative models you defined in lesson 1 to structure a given new restaurant paragraph.

#In your `restaurant_data_management.py`, copy and paste the following code block and complete the functions.

 # **Important**: Take a screenshot of your implementation of the `new_data_entry_process()` and name it `M1L3_new_data_entry_process.jpg`.

#```python
#Update your restaurant_data_structure_prompt_generation
def restaurant_data_structure_prompt_generation(restaurant_paragraph):
    base_system_msg =   f"""
                            You are a helpful restaurant locator.
                        """
    
    base_user_prompt=   f"""
                            Task:
                            Given an example below to jsonify a restaurant paragraph, convert the "restaurant description" into proper json format. 
                            Return only the output json and do not include the input in the response.
                            IMPORTANT:
                                - Respond with JSON only.
                                - No markdown.
                                - No code fences.
                                - No explanations.
                                - No introductory or trailing text.
                                - Output must start with "{" and end with "}".
                                - Output must be valid JSON that can be parsed by json.loads().

                            Return only the resulting JSON object.

                            Restaurant description:
                            {restaurant_paragraph}

                            Example:
                            Input Restaurant Description: {EXAMPLE_RESTAURANT_PARAGRAPH}
                            Output:
                            {EXAMPLE_OUTPUT}
        
                        """
    return base_system_msg, base_user_prompt

# Might need to explain why we are using granite here (cheap)
def llm_model(system_msg, prompt_txt, params=None):
    model_id = "ibm/granite-4-h-small"
    project_id = "skills-network"

    credentials = Credentials(
        url="https://us-south.ml.cloud.ibm.com"
    )

    # 1.1: Define the model by ModelInference
    model = ModelInference(
        model_id=model_id,
        credentials=credentials,
        project_id=project_id
    )

    # 1.2: Define the messages
    messages = [
        {
            "role": "system",
            "content": system_msg
        },
        {
            "role": "user",
            "content": prompt_txt
        }
    ]

    # 1.3: Get the final response output and return it
    response = model.chat(messages=messages)

    output_text = response["choices"][0]["message"]["content"]

    return output_text

def JSON_auto_repair_prompts(response, error_message):
    auto_repair_system_msg = """
    You are a helpful JSON auto repair assistant.
    """

    auto_repair_prompt = f"""
    Given the JSON output, based on the error_message, repair the JSON.

    Candidate JSON Output: {response}

    Error Message: {error_message}

    IMPORTANT:
        - Respond with JSON only.
        - No markdown.
        - No code fences.
        - No explanations.
        - No introductory or trailing text.
        - Output must start with "{{" and end with "}}".
        - Output must be valid JSON that can be parsed by json.loads().

    Return only the resulting JSON object.
    """

    return auto_repair_system_msg, auto_repair_prompt

def new_data_entry_process(paragraph, itemId):
    base_system_msg, base_user_prompt = (
        restaurant_data_structure_prompt_generation(
            restaurant_paragraph=paragraph
        )
    )

    candidate_json_output = llm_model(
        system_msg=base_system_msg,
        prompt_txt=base_user_prompt
    )

    while True:
        try:
            restaurant_data = Restaurant.model_validate_json(
                candidate_json_output
            )
            print(f"Success! Validated: {restaurant_data.name}")
            break

        except ValidationError as e:
            print(f"Validation failed: {e.json()}")

            json_system_msg, json_user_prompt = (
                JSON_auto_repair_prompts(
                    candidate_json_output,
                    e
                )
            )

            candidate_json_output = llm_model(
                system_msg=json_system_msg,
                prompt_txt=json_user_prompt
            )

    with open(FILEPATH, "r") as f:
        data = json.load(f)

    candidate_json_dict = json.loads(candidate_json_output)
    candidate_json_dict["itemId"] = itemId
    data.append(candidate_json_dict)
    save_data(data)
    

def save_data(data):
    with open(FILEPATH, "w") as f:
        json.dump(data, f, indent=4)

def load_data(file_path):
    with open(FILEPATH, "r") as f:
        data = json.load(f)
    return data

def manage_restaurants(file_path, backup_path):
    while True:
        data = load_data(file_path)
        print(f"\n🏨 RESTAURANT DATABASE | Records: {len(data)}")
        print("1. Browse All (Names)")
        print("2. View Detailed Record")
        print("3. Add New Restaurant")
        print("4. Edit Restaurant Info")
        print("5. Delete Restaurant")
        print("6. Exit")
        
        choice = input("\nAction: ")

        if choice == '1':
            print("\n--- Current Listings ---")
			# YOUR CODE HERE
			# Instruction: 
			# Iterate through the records in the data file and show their names. 
			# If name doesn't exist, print 'N/A'.
            #with open(FILEPATH, "r") as f:
                #data = json.load(f)
            for i, restaurant_data in enumerate(data):
                if "name" in restaurant_data:
                    print(restaurant_data["name"])
                else:
                    print("N/A")
        
        elif choice == '2':
			# YOUR CODE HERE:
			# Instruction: 
			# Get the record index in demand from the user with input(). Check 
			# the validity of the input index. If the index is valid, use the  
			# helper function show_restaurant_card(res, index); Otherwise, 
			# print "invalid index." 
            index = int(input("Enter the record index in demand: "))
            if (index <= 1000000):
                print("invalid index")
            else:
                show_restaurant_card(data, index)

            continue 
        elif choice in ['3', '4', '5']:
            # Strict Security Warning
            print("\n❗ SECURITY WARNING: You are entering write-mode.")
            print("Changes will be saved to the database immediately.")
            confirm = input("Are you sure? (type 'yes' to proceed): ").lower()
            if confirm != 'yes':
                print("Operation cancelled.")
                continue

            if choice == '3': # ADD NEW DATA
                itemId = 1000000 + len(data) + 1 #the item id for the new data
				
				# YOUR CODE HERE
				# Instruction:
				# First: ask the user to input a new restaurant description.
				# Second: use new_data_entry_process() to process the new paragraph.
				# Third: append the new restaurant data to the original data list.
				# Finally: save using save_data().
                restaurant_paragraph = input("Enter new restaurant paragraph : ")
                new_data_entry_process(restaurant_paragraph, index)
                print("✅ Restaurant added.")

            elif choice == '4': # EDIT DATA
				# YOUR CODE HERE
				# Instruction:
				# First: ask for the input record index.
				# Second: iterate over the keys of the current record, and ask for
				#         new values. If the user doesn't want to update, a simple 
				#         Enter can skip. Update it only when the input index is 
				#         valid.
				# Third: save with save_data() and notify ("✅ Record updated.")
                index = int(input("Enter the index you want to edit: "))
                found = "false";
                for i, restaurant_data in enumerate(data):
                    if(int(restaurant_data["itemId"]) == index):
                        found = "true"
                        restaurant_data["name"] = input("Enter new restaurant name :")
                        restaurant_data["location"] = input("Enter new restaurant location: ")
                        restaurant_data["type"] = input("Enter new restaurant type")
                        save_data(data)
                        print("✅ Record updated.")

                if found == "false":
                    print("Data not found for the input index")
                
                continue

            elif choice == '5': # DELETE DATA
				# YOUR CODE HERE
				# Instruction:
				# First: ask for the input record index.
				# Second: use pop() to delete if the index is valid.
				# Third: save_data() and notify.
                index = int(input("Enter the index you want to delete: "))
                for i, restaurant_data in enumerate(data):
                    if(int(restaurant_data["itemId"]) == index):
                        
                continue 
                #should be removed after your implementation

        elif choice == '6': # EXIT
            break
        else:
            print("Invalid input.")

def show_restaurant_card(response, index):
    for i, restaurant_data in enumerate(response):
        if(int(restaurant_data["itemId"]) == index):
            if "name" in restaurant_data:
                print(f"Restaurant name: {restaurant_data['name']}")
            if "location" in restaurant_data:
                print(f"Restaurant location: {restaurant_data['location']}")
            if "type" in restaurant_data:    
                print(f"Restaurant type: {restaurant_data['type']}")

# RUN THE UI
#if __name__ == "__main__":
#    manage_restaurants("structured_restaurant_data.json", "structured_restaurant_data.json.bak")

class TestRestaurantDatabase(unittest.TestCase):
    
    def setUp(self):
        """Create a temporary clean database for testing."""
        self.test_file = 'structured_restaurant_data_unit_test.json'
        self.test_file_backup = 'structured_restaurant_data_unit_test.json.bak'
        self.initial_data = [{"name": "Test Cafe", "location": "Test City"}]
        with open(self.test_file, 'w') as f:
            json.dump(self.initial_data, f)

    def tearDown(self):
        """Clean up the test file after tests."""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
		if os.path.exists(self.test_file_backup):
			os.remove(self.test_file_backup)

    @patch('builtins.input')
    @patch('sys.stdout', new_callable=io.StringIO)
    def test_add_and_delete_restaurant_success(self, mock_stdout, mock_input):
        """
        Test Scenario: Add a new restaurant.
        Inputs: '3' (Add), 'yes' (Confirm), 'New Burger Joint', '6' (Exit)
        """
        # We mock the sequence of user inputs
        mock_restaurant = 'The Copper Sprout is a high-concept, Modern Appalachian farm-to-table destination that blends an industrial-chic aesthetic with rustic forest charm, featuring reclaimed wood and amber lighting to create a sophisticated yet cozy vibe. Priced in the $$ category, the menu celebrates seasonal foraging and local heritage, headlined by signature dishes like Cast-Iron Smoked Trout with pickled fiddlehead ferns and hand-foraged Wild Mushroom Risotto with aged goat cheese. The experience is designed to be intimate and earthy, making it a premier spot for those seeking high-quality, smokehouse-influenced cuisine in a refined, atmospheric setting.'
        mock_input.side_effect = ['3', 'yes', mock_restaurant, '6']
        
        # Run the app
        try:
            manage_restaurants(self.test_file, self.test_file_backup)
        except SystemExit:
            pass # Handle exit if your script uses sys.exit()

        # Check if the data was actually saved
        with open(self.test_file, 'r') as f:
            data = json.load(f)
        
        print(data)
        self.assertEqual(len(data), 2)
        self.assertIn("✅ Restaurant added.", mock_stdout.getvalue())

        mock_input.side_effect = ['5', 'yes', 1, '6']
        
        # Run the app
        try:
            manage_restaurants(self.test_file, self.test_file_backup)
        except SystemExit:
            pass # Handle exit if your script uses sys.exit()

        # Check if the data was actually saved
        with open(self.test_file, 'r') as f:
            data = json.load(f)
        
        print(data)
        self.assertEqual(len(data), 1)

    @patch('builtins.input')
    @patch('sys.stdout', new_callable=io.StringIO)
    def test_delete_security_cancel(self, mock_stdout, mock_input):
        """
        Test Scenario: Try to delete but say 'no' to security warning.
        Inputs: '5' (Delete), 'no' (Cancel), '6' (Exit)
        """
        mock_input.side_effect = ['5', 'no', '6']
        
        manage_restaurants(self.test_file, self.test_file_backup)
        
        with open(self.test_file, 'r') as f:
            data = json.load(f)
        
        self.assertEqual(len(data), 1) # Data should remain unchanged
        self.assertIn("Operation cancelled.", mock_stdout.getvalue())
		
if __name__ == "__main__":
    unittest.main() # Unit Test
	# manage_restaurants(FILEPATH, BACKUP_PATH) # Actual UI Call
