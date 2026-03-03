# **Serverless Image Transformation API (AWS Lambda & S3)**

## **Project Overview**

This project implements a **Serverless Web API** designed for fetching, transforming, and uploading images on-demand. Utilizing **Amazon Web Services (AWS)**, the system follows a "Lazy Generation" pattern: images are only processed when requested by a client and are subsequently cached in S3 for high-performance retrieval.

## **Architecture**

The workflow follows these integrated steps:

* **API Gateway:** Acts as the entry point, receiving RESTful `GET` requests with image parameters.
* **AWS Lambda:** Executes Python logic to pull original assets from S3 and perform transformations.
* **Pillow (PIL):** An imaging library used within Lambda to resize and reformat images.
* **Amazon S3:** Serves as the persistent storage layer for both original and processed images.

## **Technical Implementation & Challenges**

### **1. Cross-Platform Dependency Injection**

A major challenge was the environment mismatch between the local development environment and the AWS Lambda **Python 3.14** runtime. Since **Pillow** contains C-extensions, standard `pip install` commands would result in binary incompatibility.

We resolved this by building a custom **Lambda Layer** using specific flags to fetch Linux-compatible "manylinux" wheels:

```bash
pip install \
    --platform manylinux2014_x86_64 \
    --target=python \
    --implementation cp \
    --python-version 3.14 \
    --only-binary=:all: \
    pillow requests

```

### **2. Proxy Integration & Event Handling**

We transitioned from an S3-event trigger (expecting `event['Records']`) to an **API Gateway Proxy Integration**. This allowed the Lambda function to parse `queryStringParameters` directly from the URL, enabling dynamic user input for `width`, `height`, and `format`.

## **Deployment Steps**

1. **S3:** Create a bucket and upload an image (e.g., `test.png`) to the root or an `original/` folder.
2. **IAM:** Assign a role to Lambda with `AmazonS3FullAccess` and `AWSLambdaBasicExecutionRole`.
3. **Lambda:** Deploy the `lambda_function.py` code and attach the custom Pillow layer.
4. **API Gateway:** Create a `GET` method, enable **Lambda Proxy Integration**, and add `image/png` to **Binary Media Types**.

## **Usage & Testing (Lab Part B)**

To test the API and capture traffic for network analysis, use the following URL format in **Postman**:

```text
https://{api-id}.execute-api.{region}.amazonaws.com/default/?name=test.png&width=200&height=200

```

### **Wireshark Analysis**

During testing, Wireshark was used to identify the following packet properties:

* **TCP Handshake:** The `[SYN]`, `[SYN, ACK]`, `[ACK]` sequence establishing the connection.
* **TLS 1.3:** Encryption of the application data payload.
* **HTTP Status:** Verification of `200 OK` responses containing binary image data versus `400/500` error strings.

## **Technologies Used**

* **Language:** Python 3.14
* **SDK:** Boto3 (AWS SDK for Python)
* **Libraries:** Pillow (PIL)
* **Analysis:** Wireshark, Postman

---


S3 Structure must be:
user-image-service-unique-id
 ├── original/
 │     └── test.png
 └── transformed/

API Gateway must have Binary Media Types:
image/png
image/jpeg
image/jpg


group_5_Cloud_API_Service/
├── infrastructure/          # Screenshots and configuration exports
│   ├── api-gateway-setup.png
│   ├── s3-bucket-config.png
│   └── iam-role-policy.png
│   └── lambda-function-overview.png
├── src/                     # Your actual Python source code
│   ├── lambda_function.py   # The main image transformation script
│   └── requirements.txt     # List of dependencies (Pillow, requests)
├── layers/                  # Documentation of your build process
│   └── lambda_layer.zip # The layer to attach to lambda function
├── docs/                    # Final reports for Part A and Part B
│   ├── Lab7_Technical_Report.pdf
│   └── Wireshark_Packet_Analysis.pdf
└── README.md                # Essential: How to setup and run your API

https://zlri04a4d6.execute-api.us-east-2.amazonaws.com/default/?name=test.png&width=200&height=200