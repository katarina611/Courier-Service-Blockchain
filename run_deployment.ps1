docker build -f .\owner.dockerfile --tag owner .
docker build -f .\courier.dockerfile --tag courier .
docker build -f .\customer.dockerfile --tag customer .
docker build -f .\reply.dockerfile --tag reply .

docker compose -f .\deployment.yaml up