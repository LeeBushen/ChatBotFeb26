# NVIDIA NGC and NIM Setup Guide

This guide will help you configure both NVIDIA NGC (cloud) and NIM (local) endpoints.

## NVIDIA NGC Setup (Cloud API)

### Step 1: Get Your NGC API Key

1. Go to https://org.ngc.nvidia.com/setup/api-key
2. Sign in with your NVIDIA account (create one if needed)
3. Click "Generate API Key"
4. Copy the API key (starts with `nvapi-`)

### Step 2: Configure in .env

Add your API key to the `.env` file:

```env
NGC_API_KEY=nvapi-your-actual-api-key-here
NGC_BASE_URL=https://integrate.api.nvidia.com/v1
NGC_MODEL_NAME=meta/llama3-70b-instruct
```

### Available NGC Models

You can use different models by changing `NGC_MODEL_NAME`:

- `meta/llama3-70b-instruct` - Llama 3 70B (recommended for quality)
- `meta/llama3-8b-instruct` - Llama 3 8B (faster, lower cost)
- `mistralai/mixtral-8x7b-instruct-v0.1` - Mixtral 8x7B
- `mistralai/mistral-7b-instruct-v0.2` - Mistral 7B

Check https://build.nvidia.com/ for the latest available models.

### Pricing

NGC API usage is metered. Check current pricing at:
https://build.nvidia.com/explore/discover#pricing

Free tier may be available for testing.

## NVIDIA NIM Setup (Local Inference)

NVIDIA NIM (NVIDIA Inference Microservices) allows you to run models locally on your GPU.

### Prerequisites

- NVIDIA GPU with sufficient VRAM
  - Llama 3 8B: ~16GB VRAM minimum
  - Llama 3 70B: ~140GB VRAM (multiple GPUs)
- NVIDIA Driver 525.60.13 or later
- Docker with NVIDIA Container Toolkit
- NGC API Key (for pulling NIM containers)

### Step 1: Install NVIDIA Container Toolkit

```bash
# Ubuntu/Debian
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
    sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

### Step 2: Pull NIM Container

```bash
# Login to NGC
docker login nvcr.io
# Username: $oauthtoken
# Password: Your NGC API Key

# Pull a NIM container (example: Llama 3 8B)
docker pull nvcr.io/nim/meta/llama3-8b-instruct:latest
```

### Step 3: Run NIM

```bash
# Run Llama 3 8B
docker run -d \
  --gpus all \
  --name nim-llama3-8b \
  -p 8000:8000 \
  -e NGC_API_KEY=your_ngc_api_key \
  nvcr.io/nim/meta/llama3-8b-instruct:latest
```

### Step 4: Verify NIM is Running

```bash
# Check container status
docker ps

# Test the API
curl http://localhost:8000/v1/models
```

### Step 5: Configure in .env

Update your `.env` file:

```env
NIM_BASE_URL=http://localhost:8000/v1
NIM_MODEL_NAME=meta/llama3-8b-instruct
```

## Alternative Local Options

If you don't have NVIDIA NIM, you can use other local inference options:

### Ollama (Easier Setup)

1. Install Ollama: https://ollama.ai/
2. Pull a model: `ollama pull llama3`
3. Start Ollama server (usually automatic)
4. Update `.env`:
   ```env
   NIM_BASE_URL=http://localhost:11434/v1
   NIM_MODEL_NAME=llama3
   ```

### LM Studio

1. Download LM Studio: https://lmstudio.ai/
2. Download a model through the UI
3. Start the local server (click the ↔️ icon)
4. Update `.env`:
   ```env
   NIM_BASE_URL=http://localhost:1234/v1
   NIM_MODEL_NAME=your-model-name
   ```

### Text Generation Web UI (oobabooga)

1. Install: https://github.com/oobabooga/text-generation-webui
2. Load a model
3. Enable API mode
4. Update `.env`:
   ```env
   NIM_BASE_URL=http://localhost:5000/v1
   NIM_MODEL_NAME=your-model-name
   ```

## Troubleshooting

### NGC API Issues

**Error: Invalid API Key**
- Verify the key is correct and starts with `nvapi-`
- Ensure there are no spaces or quotes in the `.env` file
- Check your NGC account is active

**Error: Rate Limit Exceeded**
- Wait a few minutes before retrying
- Consider upgrading your NGC plan
- Switch to local NIM for unlimited usage

### NIM Issues

**Container Won't Start**
- Check GPU availability: `nvidia-smi`
- Verify NVIDIA Container Toolkit: `docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi`
- Check logs: `docker logs nim-llama3-8b`

**Out of Memory**
- Use a smaller model (8B instead of 70B)
- Close other GPU applications
- Adjust batch size or context length in NIM config

**Connection Refused**
- Verify container is running: `docker ps`
- Check port mapping: `docker port nim-llama3-8b`
- Ensure no firewall blocking localhost:8000

## Comparing NGC vs Local NIM

| Feature | NGC (Cloud) | NIM (Local) |
|---------|-------------|-------------|
| Setup | Easy | Complex |
| Hardware | None required | NVIDIA GPU required |
| Cost | Pay per use | Free after setup |
| Speed | Internet dependent | GPU dependent |
| Privacy | Data sent to cloud | Fully private |
| Models | Many available | Limited by hardware |
| Scaling | Automatic | Manual |

## Recommendations

- **For Development/Testing**: Use NGC (easier setup, no hardware requirements)
- **For Production**: Use NIM if you have the hardware (privacy, no API costs)
- **For Prototyping**: Start with NGC, migrate to NIM later if needed
- **For Privacy-Sensitive Data**: Use NIM (data never leaves your system)

## Need Help?

- **NGC Documentation**: https://docs.nvidia.com/ngc/
- **NIM Documentation**: https://docs.nvidia.com/nim/
- **NGC Support**: https://ngc.nvidia.com/support
- **Community Forums**: https://forums.developer.nvidia.com/
