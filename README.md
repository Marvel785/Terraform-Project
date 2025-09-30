# URL Shortener - AWS Serverless Application

A production-ready URL shortener service built with AWS serverless architecture using Terraform for infrastructure as code.

## 🏗️ Architecture Overview

This application uses a fully serverless architecture on AWS:

- **Frontend**: Static website hosted on S3, delivered via CloudFront CDN
- **API**: AWS API Gateway with Lambda functions
- **Database**: DynamoDB for storing URL mappings
- **Infrastructure**: Terraform for automated deployment

### Architecture Flow

1. User submits a long URL through the web interface
2. API Gateway receives the POST request
3. Lambda function generates a short code and stores the mapping in DynamoDB
4. Short URL is returned to the user
5. When accessing a short URL, API Gateway triggers the redirect Lambda
6. Lambda retrieves the original URL from DynamoDB and performs a 302 redirect

## 📁 Project Structure

```
.
├── lambda/
│   ├── create_short_url.py    # Lambda function to create short URLs
│   └── redirect_url.py         # Lambda function to handle redirects
├── templates/
│   ├── index.html.tpl          # Frontend HTML template
│   └── error.html.tpl          # Error page template
├── api-gateway.tf              # API Gateway configuration
├── cloudfront.tf               # CloudFront distribution setup
├── dynamodb.tf                 # DynamoDB table definition
├── lambda.tf                   # Lambda functions and IAM roles
├── main.tf                     # Terraform provider configuration
├── outputs.tf                  # Terraform outputs
├── s3-frontend.tf              # S3 bucket for frontend hosting
└── variables.tf                # Terraform variables
```

## 🔧 Infrastructure Components

### DynamoDB (`dynamodb.tf`)

**Table**: `url-shortener`
- **Primary Key**: `short_code` (String)
- **Billing Mode**: Pay-per-request (scales automatically)
- **TTL**: Enabled on `expires_at` attribute (URLs expire after 365 days)
- **Attributes Stored**:
  - `short_code`: The shortened code (6 characters)
  - `original_url`: The original long URL
  - `created_at`: ISO timestamp of creation
  - `visit_count`: Number of times the URL has been accessed
  - `expires_at`: Unix timestamp for automatic deletion

### Lambda Functions (`lambda.tf`)

#### 1. Create Short URL (`create_short_url.py`)
- **Runtime**: Python 3.9
- **Timeout**: 30 seconds
- **Function**: 
  - Receives POST requests with a URL
  - Generates a 6-character short code using MD5 hash + base64 encoding
  - Stores the mapping in DynamoDB
  - Returns the short code to the user

#### 2. Redirect URL (`redirect_url.py`)
- **Runtime**: Python 3.9
- **Timeout**: 30 seconds
- **Function**:
  - Receives GET requests with a short code
  - Looks up the original URL in DynamoDB
  - Increments the visit counter
  - Returns a 302 redirect to the original URL

**IAM Permissions**:
- CloudWatch Logs (for logging)
- DynamoDB read/write operations

### API Gateway (`api-gateway.tf`)

**Endpoints**:
- `POST /` - Create a short URL
- `GET /{short_code}` - Redirect to original URL
- `OPTIONS /` and `OPTIONS /{short_code}` - CORS preflight

**Features**:
- CORS enabled for all origins
- AWS_PROXY integration with Lambda
- Automatic deployment triggers on configuration changes

### S3 Frontend (`s3-frontend.tf`)

**Bucket Configuration**:
- Static website hosting enabled
- Public read access for all objects
- Template-based HTML files with API URL injection

**Files**:
- `index.html` - Main interface for creating short URLs
- `error.html` - Error page for invalid requests

### CloudFront (`cloudfront.tf`)

**Distribution Settings**:
- Origin: S3 website endpoint
- HTTPS redirect enabled
- Global edge locations (PriceClass_100)
- Default caching (1 hour TTL)

## 🚀 Deployment Instructions

### Prerequisites

1. **AWS Account** with appropriate permissions
2. **Terraform** installed (>= 1.0)
3. **AWS CLI** configured with credentials
4. **Python 3.9** for Lambda functions

### Step-by-Step Deployment

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd url-shortener
```

#### 2. Prepare Lambda Functions

Create deployment packages:

```bash
# Create lambda directory if it doesn't exist
mkdir -p lambda

# Package create_short_url function
cd lambda
zip create_short_url.zip create_short_url.py
zip redirect_url.zip redirect_url.py
cd ..
```

#### 3. Initialize Terraform

```bash
terraform init
```

#### 4. Review the Deployment Plan

```bash
terraform plan
```

#### 5. Deploy Infrastructure

```bash
terraform apply
```

Type `yes` when prompted to confirm deployment.

#### 6. Get the Outputs

After successful deployment, Terraform will output:

```
api_gateway_url = "https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/prod"
cloudfront_distribution_url = "xxxxxxxxxxxxxx.cloudfront.net"
dynamodb_table_name = "url-shortener"
frontend_url = "http://url-shortener-frontend-xxxxxxxx.s3-website-us-east-1.amazonaws.com"
```

### Access Your Application

**Primary URL**: Use the CloudFront URL for production:
```
https://xxxxxxxxxxxxxx.cloudfront.net
```

**Alternative**: S3 website URL (for testing):
```
http://url-shortener-frontend-xxxxxxxx.s3-website-us-east-1.amazonaws.com
```

## 🎯 Usage

### Creating a Short URL

1. Open the frontend URL in your browser
2. Enter a long URL in the input field
3. Click "Shorten URL"
4. Copy the generated short URL

### Using a Short URL

Access the short URL:
```
https://xxxxxxxxxxxxxx.cloudfront.net/prod/{short_code}
```

You'll be automatically redirected to the original URL.

## 🔧 Configuration

### Customizable Variables (`variables.tf`)

```hcl
# Change AWS region
aws_region = "us-east-1"

# Change DynamoDB table name
table_name = "url-shortener"

# Change API name
api_name = "url-shortener-api"

# Change frontend bucket prefix
frontend_bucket_name = "url-shortener-frontend"
```

### Modify URL Expiration

Edit `create_short_url.py`:

```python
# Change from 365 days to desired duration
'expires_at': int((datetime.utcnow() + timedelta(days=365)).timestamp())
```

### Modify Short Code Length

Edit `create_short_url.py`:

```python
# Change from 6 characters to desired length
def generate_short_code(url, length=6):
```

## 📊 Monitoring

### CloudWatch Logs

Lambda function logs are automatically sent to CloudWatch:

```
/aws/lambda/create-short-url
/aws/lambda/redirect-url
```

### DynamoDB Metrics

Monitor in the AWS Console:
- Read/Write capacity units
- Item count
- Storage size

### API Gateway Metrics

Track in CloudWatch:
- Request count
- Latency
- Error rates (4xx, 5xx)

## 💰 Cost Estimation

**Monthly costs for moderate usage** (approximate):

- **API Gateway**: $3.50 per million requests
- **Lambda**: $0.20 per million requests (first 1M free)
- **DynamoDB**: $1.25 per million write requests (first 25 GB free)
- **S3**: $0.023 per GB stored
- **CloudFront**: $0.085 per GB transferred (first 1 TB)

**Example**: 10,000 URLs/month with 100,000 redirects ≈ $1-2/month

## 🔒 Security Considerations

### Current Implementation

- CORS enabled for all origins (`*`)
- No authentication required
- Public S3 bucket for frontend
- DynamoDB table not encrypted at rest (uses AWS default)

### Production Recommendations

1. **Add Authentication**: Implement API key or Cognito
2. **Rate Limiting**: Add API Gateway throttling
3. **Input Validation**: Enhance URL validation
4. **DynamoDB Encryption**: Enable customer-managed keys
5. **WAF**: Add AWS WAF to API Gateway
6. **Restrict CORS**: Limit to specific domains
7. **Monitoring**: Set up CloudWatch alarms

## 🧪 Testing

### Test URL Creation

```bash
curl -X POST https://your-api-url/prod \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com"}'
```

### Test Redirect

```bash
curl -I https://your-api-url/prod/{short_code}
```

## 🛠️ Troubleshooting

### Lambda Function Errors

Check CloudWatch Logs:
```bash
aws logs tail /aws/lambda/create-short-url --follow
```

### CORS Issues

Ensure OPTIONS methods are deployed:
```bash
terraform apply -replace=aws_api_gateway_deployment.deployment
```

### DynamoDB Access Denied

Verify IAM role has correct permissions in `lambda.tf`

### S3 Website Not Loading

Check bucket policy allows public access:
```bash
aws s3api get-bucket-policy --bucket your-bucket-name
```

## 🔄 Updates and Maintenance

### Update Lambda Code

1. Modify the Python files
2. Re-zip the functions
3. Run `terraform apply`

### Update Frontend

1. Modify template files
2. Run `terraform apply`
3. Invalidate CloudFront cache (optional):
```bash
aws cloudfront create-invalidation \
  --distribution-id YOUR_DIST_ID \
  --paths "/*"
```

## 🗑️ Cleanup

To destroy all resources:

```bash
terraform destroy
```

**Warning**: This will delete all URLs and data permanently.

## 📝 License

This project is provided as-is for educational and personal use.

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📧 Support

For issues or questions, please check:
- AWS CloudWatch Logs for Lambda errors
- API Gateway execution logs
- Terraform output for resource ARNs