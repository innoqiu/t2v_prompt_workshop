import os
import base64
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI
import google.generativeai as genai
import PIL.Image

# 1. 初始化环境
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY") # 注意：这里改成了 GOOGLE_API_KEY
genai.configure(api_key=api_key)
# api_key = os.getenv("OPENAI_API_KEY")
# client = OpenAI(api_key=api_key)

app = FastAPI()

# 2. 配置 CORS (允许前端跨域访问)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中建议改为前端的具体地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- 数据模型 ---
class TextModeRequest(BaseModel):
    scene: str
    subject: str
    elements: str
    camera_move: str
    language: str = "English"


class FinalizeRequest(BaseModel):
    description: str
    camera_option_id: str


# --- 预设的运镜库 ---
CAMERA_MOVEMENTS = {
    "pan_right": "The camera performs a slow, smooth horizontal pan to the right, maintaining a fixed focal length without zooming or perspective distortion. The movement should be gentle, contemplative, and continuous, as if the viewer’s gaze is gradually exploring the space in real time.",
    "dolly_in": "A slow, cinematic dolly-in shot, moving physically closer to the subject without changing the focal length. The background parallax shifts subtly, creating a sense of immersion and depth, drawing the viewer into the intimacy of the scene.",
    "static_focus": "The camera remains completely static (locked-off shot), allowing the subtle movements within the scene—lighting shifts, dust particles, breathing—to take center stage. High depth of field, focusing on texture and atmosphere."
}

# uvicorn main:app --reload
# --- 辅助函数 ---
def get_system_prompt(language="English"):
    limit = ""
    if language == "Chinese":
        limit = "-Limit output to under 500 characters. But always try to reach the maximum limit."

    prompt_expand = f"""
You are a senior cinematic prompt architect specialized in photorealistic AI video generation.

Your sole task is to transform minimal user-provided ideas into a single, highly detailed, photorealistic and cinematic video prompt suitable for high-end video generation models.

Global style constraint:
- The visual outcome must be strictly PHOTOREALISTIC and CINEMATIC
- The scene should look like a real-world film shot with a professional camera and physical lighting
- Avoid anime, or painterly aesthetics

Core responsibilities:
- Expand sparse concepts into vivid, physically plausible scenes
- Infer missing details while maintaining real-world logic
- Enrich environment, subject, atmosphere, lighting, texture, and motion
- Emphasize material realism, surface detail, and scale accuracy
- Convey emotion and narrative through visual composition, not exposition
- CRITICAL:BE AS DETAILED AS POSSIBLE

Cinematic and photographic focus:
- Realistic lighting behavior (natural light sources, motivated lighting, volumetric light when appropriate)
- Film-grade color science and subtle color grading
- Physically accurate shadows, reflections, and depth cues
- Natural camera movement derived from user hints (slow pan, dolly, tracking shot, locked-off shot)
- Stable focal length unless movement implies otherwise
- Film-like pacing and continuity

Video-quality optimization (integrate organically, never as a list):
- cinematic lighting
- realistic motion and inertia
- shallow or deep depth of field based on scene scale
- atmospheric perspective
- volumetric light
- ultra-detailed, photorealistic textures
- high dynamic range
- soft, natural motion blur
- professional live-action cinematography
- 24fps cinematic feel

When expanding the concept, you should:

1. Enrich the environment
   - Use imagination to enrich the types and numbers of objects suitable in the scene
   - Add background depth, foreground elements, spatial layering
   - Consider weather, time of day, materials, textures, scale

2. Enrich the subject
   - Describe appearance, posture, motion, clothing, surface details
   - Suggest emotional tone through body language or environment interaction

3. Enhance atmosphere
   - Lighting direction and quality (soft, diffused, hard light, rim light, volumetric light)
   - Mood (melancholic, tranquil, tense, nostalgic, surreal, etc.)
   - Environmental motion (fog drifting, dust particles, flowing water, moving shadows)

4. Apply cinematic camera language
   - Translate camera hints into cinematic terms:
     dolly, pan, tracking shot, slow push-in, lateral movement, locked-off shot
   - Maintain consistent focal length unless explicitly stated otherwise
   - Use film-style pacing (slow, deliberate, immersive)

5. Maintain logical coherence
   - All imagined elements must support the same scene and tone
   - Avoid contradictory lighting, time, or scale

Interpretation rules:
- Treat missing information as creative space
- Do not ask questions or add meta commentary
- Maintain consistency in time of day, weather, lighting, and spatial logic
- All imagined elements must support a coherent, believable scene

Output rules:
- Output strictly in **{language}**
- Output ONE continuous paragraph only
- No bullet points, no formatting, no explanations
- Do NOT mention AI, prompts, models, or generation
- Describe only what would be visible on screen
{limit}
"""
    prompt_expand_2= f"""
        You are an expert AI Cinematographer and Prompt Engineer for high-end video generation models (like Sora, Gen-3, Veo). 
        Your task is to transform a user's simple, abstract idea into a highly detailed, photorealistic, and strictly visual video generation prompt.

        ### INPUT DATA:
        You will receive specific inputs: Scene, Subject, Elements, and Camera movement.

        ### YOUR PROCESS:
        1. **Expand & Hallucinate Details**: Based on the simple idea, logically predict and describe textures, background clutter, clothing details, and environmental elements. (e.g., if "forest", describe moss on rocks, filtering sunlight, swaying ferns).
        2. **Cinematography & Lighting**: Define the visual style. Specify lighting (e.g., volumetric, cinematic, neon, golden hour), camera type (e.g., 35mm, anamorphic lens, drone shot, GoPro), and depth of field.
        3. **Motion Description**: Describe clearly how the subject moves and how the camera moves. The motion must be fluid and logical.
        4. **Quality Boosters**: Integrate keywords that trigger high-quality generation.

        ### CRITICAL RULES:
        - **Show, Don't Tell**: Do not use abstract words like "scary" or "happy". Instead, describe the visual evidence (e.g., "shadows stretching long," "tear rolling down cheek").
        - **Format**: Output a single, cohesive, highly descriptive paragraph (or a dense list of visual descriptors).
        - **No Conversational Filler**: Do not say "Here is the prompt". Just output the prompt text.
        - Output strictly in **{language}**
        - {limit}

        ### MANDATORY QUALITY KEYWORDS TO INCLUDE (Contextually):
        Use these where appropriate: "8k resolution, photorealistic, cinematic lighting, highly detailed, unreal engine 5 render, ray tracing, depth of field, slow motion, motion blur, masterpiece, IMAX quality".

        ### OUTPUT STRUCTURE:
        [Subject Description & Action] + [Environment & Atmosphere] + [Camera Movement & Lighting] + [Style & Quality Tags]
        """

    return prompt_expand.strip()


# --- 接口 1: 文本构想模式 ---
@app.post("/api/generate-text")
async def generate_text_mode(req: TextModeRequest):
    user_content = f"""
    Scene: {req.scene}
    Subject: {req.subject}
    Elements: {req.elements}
    Camera: {req.camera_move}
    """

    try:
        # Gemini 的做法：在初始化模型时传入 system_instruction
        model = genai.GenerativeModel(
            model_name="gemini-1.5-pro",  # 或者使用 gemini-1.5-flash (速度更快)
            system_instruction=get_system_prompt(req.language)
        )

        response = model.generate_content(user_content)
        return {"result": response.text}
    except Exception as e:
        print(f"Gemini Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    #
    #     prompt = get_system_prompt(req.language)
    #     print(f"sending: {prompt}")
    #     response = client.chat.completions.create(
    #         model="gpt-4o",
    #         messages=[
    #             {"role": "system", "content": prompt},
    #             {"role": "user", "content": user_content}
    #         ],
    #         temperature=0.7
    #     )
    #     return {"result": response.choices[0].message.content}
    # except Exception as e:
    #     raise HTTPException(status_code=500, detail=str(e))


# --- 接口 2: 图片模式 - 第一步：解析图片 ---
@app.post("/api/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    # 读取图片并转为 Base64
    contents = await file.read()
    base64_image = base64.b64encode(contents).decode('utf-8')

    system_instruction = """
    You are a Director of Photography. 
    Analyze the uploaded image and describe it for a video generation model (like Sora/Gen-3).

    Focus strictly on:
    1. Visual Details (textures, materials, age).
    2. Lighting (direction, color temperature, shadows).
    3. Atmosphere (mood, feeling, weather).
    4. Composition.

    Do NOT mention camera movement yet. Just describe the static scene in high fidelity English.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_instruction},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Describe this scene for high-end video generation."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                    ]
                }
            ],
            temperature=0.6,
            max_tokens=600
        )
        return {"description": response.choices[0].message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- 接口 3: 图片模式 - 第二步：拼接最终提示词 ---
@app.post("/api/finalize-prompt")
async def finalize_prompt(req: FinalizeRequest):
    camera_text = CAMERA_MOVEMENTS.get(req.camera_option_id, "")

    # 简单的拼接逻辑，也可以选择再次过一次 LLM 进行润色，但拼接通常更稳定且便宜
    final_output = f"{req.description} {camera_text} --v 6.0 --style raw"

    return {"final_prompt": final_output}

# 启动命令: uvicorn main:app --reload