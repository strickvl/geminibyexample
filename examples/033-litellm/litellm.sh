# Install LiteLLM and Pydantic
$ uv pip install litellm pydantic

# Set `GEMINI_API_KEY` in your environment, then run the script
$ export GEMINI_API_KEY="<your-gemini-api-key>"
$ uv run litellm-example.py
Siamese cats have temperature-sensitive fur: cooler parts of their body like their ears, paws, and tail grow darker than their warmer torso.
{'topic': 'Maine Coon cats', 'summary': 'One of the largest domestic cat breeds, known for shaggy coats, tufted ears, and a friendly temperament.', 'fun_fact': 'Many Maine Coons are polydactyl, meaning they are born with extra toes that help them walk on snow.'}
