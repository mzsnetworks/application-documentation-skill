FROM golang:1.22-alpine AS build
WORKDIR /src
COPY go.mod ./
RUN go mod download
COPY *.go ./
RUN CGO_ENABLED=0 go build -o /out/ingest .

FROM gcr.io/distroless/static
COPY --from=build /out/ingest /ingest
EXPOSE 8081
ENTRYPOINT ["/ingest"]
