param(
    [string]$ClientId = $env:LLM_GATEWAY_CLIENT_ID,
    [string]$ClientSecret = $env:LLM_GATEWAY_CLIENT_SECRET,
    [string]$TokenUrl = "https://llmgateway-qa.sysco.com/token",
    [string]$EnvFilePath = "$(Get-Location)\.env"
)

if (Test-Path $EnvFilePath) {
    Get-Content $EnvFilePath | ForEach-Object {
        if ($_ -match '^(\w+)\s*=\s*"?(.*?)"?\s*$') {
            $key = $matches[1]
            $value = $matches[2]
            if (-not [Environment]::GetEnvironmentVariable($key)) {
                [Environment]::SetEnvironmentVariable($key, $value)
            }
        }
    }
}

if (-not $ClientId) { $ClientId = $env:LLM_GATEWAY_CLIENT_ID }
if (-not $ClientSecret) { $ClientSecret = $env:LLM_GATEWAY_CLIENT_SECRET }

if (-not $ClientId -or -not $ClientSecret) {
    Write-Error "LLM_GATEWAY_CLIENT_ID and LLM_GATEWAY_CLIENT_SECRET must be set as environment variables or passed as parameters."
    exit 1
}

$body = @{
    client_id     = $ClientId
    client_secret = $ClientSecret
    grant_type    = "client_credentials"
}

try {
    $response = Invoke-RestMethod -Method Post -Uri $TokenUrl -ContentType "application/x-www-form-urlencoded" -Body $body
    $response | ConvertTo-Json -Depth 5
} catch {
    Write-Error $_
    exit 1
}
