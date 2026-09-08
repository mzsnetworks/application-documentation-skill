terraform {
  required_version = ">= 1.7"

  backend "s3" {
    bucket = "pulsegrid-tfstate"
    key    = "prod/terraform.tfstate"
    region = "eu-west-1"
  }
}

provider "aws" {
  region = var.region
}

# Cluster, node groups and IRSA roles. The module is published to the company's private
# Terraform registry; its inputs beyond the ones set here are not documented in this repo.
module "cluster" {
  source  = "app.terraform.io/pulsegrid/eks-baseline/aws"
  version = "3.4.1"

  name        = "pulsegrid-${var.environment}"
  environment = var.environment
  node_count  = var.node_count
}

resource "aws_db_instance" "pulsegrid" {
  identifier              = "pulsegrid-${var.environment}"
  engine                  = "postgres"
  engine_version          = "16.3"
  instance_class          = var.db_instance_class
  allocated_storage       = 100
  storage_encrypted       = true
  backup_retention_period = 7
  skip_final_snapshot     = false
}

resource "aws_s3_bucket" "cold" {
  bucket = "pulsegrid-cold-${var.environment}"
}

resource "aws_msk_cluster" "readings" {
  cluster_name           = "pulsegrid-${var.environment}"
  kafka_version          = "3.7.x"
  number_of_broker_nodes = var.kafka_brokers

  broker_node_group_info {
    instance_type = "kafka.m5.large"
    client_subnets = module.cluster.private_subnet_ids
  }
}
