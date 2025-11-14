aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 321199207327.dkr.ecr.us-east-1.amazonaws.com
docker build --platform linux/amd64 -t skott-dev:backend .
docker tag skott-dev:backend 321199207327.dkr.ecr.us-east-1.amazonaws.com/skott-dev:backend
docker push 321199207327.dkr.ecr.us-east-1.amazonaws.com/skott-dev:backend
