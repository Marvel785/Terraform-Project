# IAM role for Lambda functions
resource "aws_iam_role" "lambda_role" {
  name = "url-shortener-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

# IAM policy for Lambda functions
resource "aws_iam_role_policy" "lambda_policy" {
  name = "url-shortener-lambda-policy"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem",
          "dynamodb:Query",
          "dynamodb:Scan"
        ]
        Resource = [
          aws_dynamodb_table.url_shortener.arn,
          "${aws_dynamodb_table.url_shortener.arn}/index/*"
        ]
      }
    ]
  })
}

# Create short URL Lambda function
resource "aws_lambda_function" "create_short_url" {
  filename         = "lambda/create_short_url.zip"
  function_name    = "create-short-url"
  role            = aws_iam_role.lambda_role.arn
  handler         = "create_short_url.lambda_handler"
  runtime         = "python3.9"
  timeout         = 30

  environment {
    variables = {
      TABLE_NAME = aws_dynamodb_table.url_shortener.name
    }
  }

  depends_on = [
    aws_iam_role_policy.lambda_policy
  ]
}

# Redirect Lambda function
resource "aws_lambda_function" "redirect_url" {
  filename         = "lambda/redirect_url.zip"
  function_name    = "redirect-url"
  role            = aws_iam_role.lambda_role.arn
  handler         = "redirect_url.lambda_handler"
  runtime         = "python3.9"
  timeout         = 30

  environment {
    variables = {
      TABLE_NAME = aws_dynamodb_table.url_shortener.name
    }
  }

  depends_on = [
    aws_iam_role_policy.lambda_policy
  ]
}