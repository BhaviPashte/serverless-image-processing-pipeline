# Serverless Image Processing Pipeline

A fully serverless AWS project that:
- Uploads high-resolution images
- Automatically resizes them using Lambda
- Returns downloadable optimized versions

## Tech Stack
- AWS S3
- AWS Lambda
- API Gateway
- Pillow
- HTML / JavaScript

## Features
- Pre-signed S3 uploads
- Automatic image resizing (1080p / 720p / 480p)
- Secure pre-signed download URLs
- No servers required

## How It Works
1. Frontend requests upload URL
2. Image uploaded directly to S3
3. S3 triggers image processor Lambda
4. Processed images stored in output bucket
5. Frontend fetches downloadable URLs

## Deployment
- Create 2 S3 buckets (input/output)
- Configure CORS
- Deploy 3 Lambda functions
- Attach IAM role
- Host frontend in S3 static website

## Status
✅ Production ready
