import json
import os

from google import genai


class GeminiService:

    client = None

    @classmethod
    def initialize(cls):

        try:

            os.environ[
                "GOOGLE_APPLICATION_CREDENTIALS"
            ] = (
                "/home/"
                "dhayanithi-anandan/"
                "PD/TICM/"
                "ticm-qa.json"
            )

            cls.client = genai.Client(
                vertexai=True,
                project="ticm-qa",
                location="us-central1"
            )

            print("Gemini Initialized")

        except Exception as e:

            print(
                f"Gemini Init Error: {e}"
            )

    @classmethod
    def _ensure_client(cls):

        if cls.client is None:
            cls.initialize()

    @classmethod
    async def generate_response(
        cls,
        prompt: str
    ) -> str:

        try:

            cls._ensure_client()

            response = cls.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            return response.text

        except Exception as e:

            print(f"Gemini Error: {e}")

            return (
                "AIRA encountered "
                "an AI issue."
            )

    @classmethod
    async def generate_json_response(
        cls,
        prompt: str
    ) -> dict:

        try:

            cls._ensure_client()

            response = cls.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            raw_text = response.text.strip()

            # Remove markdown JSON wrappers if Gemini adds them
            raw_text = raw_text.replace(
                "```json",
                ""
            ).replace(
                "```",
                ""
            ).strip()

            return json.loads(raw_text)

        except json.JSONDecodeError as e:

            print(
                f"Gemini JSON Parse Error: {e}"
            )

            return {
                "tool_name": None,
                "arguments": {},
                "reason": (
                    "Invalid JSON returned "
                    "by Gemini"
                )
            }

        except Exception as e:

            print(
                f"Gemini Planner Error: {e}"
            )

            return {
                "tool_name": None,
                "arguments": {},
                "reason": str(e)
            }
