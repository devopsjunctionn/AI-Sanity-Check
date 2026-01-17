"""
Package Indexer

Indexes popular Python packages using introspection.
Expanded to cover 50+ most commonly used packages by developers.
"""

import importlib
import inspect
from typing import Generator, List


# Comprehensive list of popular packages organized by category
POPULAR_PACKAGES = {
    # ===== AWS =====
    "boto3": {
        "description": "AWS SDK for Python",
        "submodules": ["boto3", "boto3.session", "boto3.resources.base"],
    },
    "botocore": {
        "description": "Low-level AWS SDK",
        "submodules": ["botocore", "botocore.exceptions"],
    },
    
    # ===== HTTP & Web =====
    "requests": {
        "description": "HTTP library",
        "submodules": ["requests", "requests.auth", "requests.exceptions"],
    },
    "httpx": {
        "description": "Async HTTP client",
        "submodules": ["httpx"],
    },
    "aiohttp": {
        "description": "Async HTTP client/server",
        "submodules": ["aiohttp"],
    },
    "urllib3": {
        "description": "HTTP client",
        "submodules": ["urllib3"],
    },
    
    # ===== Web Frameworks =====
    "flask": {
        "description": "Web framework",
        "submodules": ["flask", "flask.json"],
    },
    "django": {
        "description": "Web framework",
        "submodules": ["django", "django.db", "django.http", "django.urls"],
    },
    "fastapi": {
        "description": "Modern web framework",
        "submodules": ["fastapi", "fastapi.responses"],
    },
    "starlette": {
        "description": "ASGI framework",
        "submodules": ["starlette", "starlette.responses"],
    },
    
    # ===== Data Science =====
    "pandas": {
        "description": "Data analysis library",
        "submodules": ["pandas", "pandas.core.frame", "pandas.core.series"],
    },
    "numpy": {
        "description": "Numerical computing",
        "submodules": ["numpy", "numpy.linalg", "numpy.random", "numpy.fft"],
    },
    "scipy": {
        "description": "Scientific computing",
        "submodules": ["scipy", "scipy.stats", "scipy.optimize"],
    },
    "matplotlib": {
        "description": "Plotting library",
        "submodules": ["matplotlib", "matplotlib.pyplot"],
    },
    "seaborn": {
        "description": "Statistical visualization",
        "submodules": ["seaborn"],
    },
    "plotly": {
        "description": "Interactive plotting",
        "submodules": ["plotly", "plotly.express", "plotly.graph_objects"],
    },
    
    # ===== Machine Learning =====
    "sklearn": {
        "description": "Machine learning",
        "submodules": ["sklearn", "sklearn.model_selection", "sklearn.preprocessing", "sklearn.metrics"],
    },
    "tensorflow": {
        "description": "Deep learning",
        "submodules": ["tensorflow", "tensorflow.keras"],
    },
    "torch": {
        "description": "PyTorch deep learning",
        "submodules": ["torch", "torch.nn", "torch.optim"],
    },
    "transformers": {
        "description": "Hugging Face transformers",
        "submodules": ["transformers"],
    },
    
    # ===== Database =====
    "sqlalchemy": {
        "description": "SQL toolkit and ORM",
        "submodules": ["sqlalchemy", "sqlalchemy.orm"],
    },
    "pymongo": {
        "description": "MongoDB driver",
        "submodules": ["pymongo"],
    },
    "redis": {
        "description": "Redis client",
        "submodules": ["redis"],
    },
    "psycopg2": {
        "description": "PostgreSQL adapter",
        "submodules": ["psycopg2"],
    },
    "pymysql": {
        "description": "MySQL driver",
        "submodules": ["pymysql"],
    },
    
    # ===== Testing =====
    "pytest": {
        "description": "Testing framework",
        "submodules": ["pytest"],
    },
    "unittest": {
        "description": "Unit testing",
        "submodules": ["unittest", "unittest.mock"],
    },
    "mock": {
        "description": "Mocking library",
        "submodules": ["mock"],
    },
    
    # ===== Utilities =====
    "click": {
        "description": "CLI creation toolkit",
        "submodules": ["click"],
    },
    "typer": {
        "description": "CLI toolkit",
        "submodules": ["typer"],
    },
    "pydantic": {
        "description": "Data validation",
        "submodules": ["pydantic"],
    },
    "attrs": {
        "description": "Class utilities",
        "submodules": ["attrs", "attr"],
    },
    "loguru": {
        "description": "Logging made simple",
        "submodules": ["loguru"],
    },
    "tqdm": {
        "description": "Progress bars",
        "submodules": ["tqdm"],
    },
    "rich": {
        "description": "Rich text and formatting",
        "submodules": ["rich", "rich.console", "rich.table"],
    },
    
    # ===== File Handling =====
    "yaml": {
        "description": "YAML parser",
        "submodules": ["yaml"],
    },
    "toml": {
        "description": "TOML parser",
        "submodules": ["toml"],
    },
    "openpyxl": {
        "description": "Excel file handling",
        "submodules": ["openpyxl"],
    },
    "xlrd": {
        "description": "Excel reading",
        "submodules": ["xlrd"],
    },
    "csv": {
        "description": "CSV file handling",
        "submodules": ["csv"],
    },
    "json": {
        "description": "JSON encoder/decoder",
        "submodules": ["json"],
    },
    "xml": {
        "description": "XML processing",
        "submodules": ["xml.etree.ElementTree"],
    },
    
    # ===== Async =====
    "asyncio": {
        "description": "Async I/O",
        "submodules": ["asyncio"],
    },
    "celery": {
        "description": "Distributed task queue",
        "submodules": ["celery"],
    },
    
    # ===== Security & Auth =====
    "cryptography": {
        "description": "Cryptographic recipes",
        "submodules": ["cryptography", "cryptography.fernet"],
    },
    "jwt": {
        "description": "JSON Web Tokens",
        "submodules": ["jwt"],
    },
    "passlib": {
        "description": "Password hashing",
        "submodules": ["passlib"],
    },
    
    # ===== DevOps =====
    "docker": {
        "description": "Docker SDK",
        "submodules": ["docker"],
    },
    "kubernetes": {
        "description": "Kubernetes client",
        "submodules": ["kubernetes"],
    },
    "paramiko": {
        "description": "SSH client",
        "submodules": ["paramiko"],
    },
    "fabric": {
        "description": "Remote execution",
        "submodules": ["fabric"],
    },
    
    # ===== Date/Time =====
    "dateutil": {
        "description": "Date utilities",
        "submodules": ["dateutil", "dateutil.parser", "dateutil.relativedelta"],
    },
    "arrow": {
        "description": "Better dates/times",
        "submodules": ["arrow"],
    },
    "pendulum": {
        "description": "Date/time handling",
        "submodules": ["pendulum"],
    },
    
    # ===== Image Processing =====
    "PIL": {
        "description": "Pillow image library",
        "submodules": ["PIL", "PIL.Image"],
    },
    "cv2": {
        "description": "OpenCV",
        "submodules": ["cv2"],
    },
    
    # ===== API & Serialization =====
    "marshmallow": {
        "description": "Object serialization",
        "submodules": ["marshmallow"],
    },
    "graphene": {
        "description": "GraphQL framework",
        "submodules": ["graphene"],
    },
    
    # ===== Networking =====
    "websocket": {
        "description": "WebSocket client",
        "submodules": ["websocket"],
    },
    "socket": {
        "description": "Low-level networking",
        "submodules": ["socket"],
    },
}


# Comprehensive boto3 client methods for common AWS services
BOTO3_CLIENT_METHODS = {
    "s3": [
        "create_bucket", "delete_bucket", "list_buckets", "head_bucket",
        "put_object", "get_object", "delete_object", "list_objects", "list_objects_v2",
        "copy_object", "upload_file", "download_file", "generate_presigned_url",
        "generate_presigned_post", "head_object", "delete_objects", "get_bucket_location",
        "put_bucket_versioning", "get_bucket_versioning", "put_object_acl", "get_object_acl"
    ],
    "ec2": [
        "run_instances", "terminate_instances", "describe_instances", "start_instances",
        "stop_instances", "create_image", "describe_images", "create_key_pair",
        "describe_key_pairs", "create_security_group", "describe_security_groups",
        "authorize_security_group_ingress", "create_vpc", "describe_vpcs", "create_subnet"
    ],
    "lambda": [
        "invoke", "create_function", "delete_function", "update_function_code",
        "update_function_configuration", "list_functions", "get_function",
        "add_permission", "remove_permission", "publish_version", "create_alias"
    ],
    "dynamodb": [
        "put_item", "get_item", "delete_item", "update_item", "query", "scan",
        "create_table", "delete_table", "describe_table", "list_tables",
        "batch_write_item", "batch_get_item", "transact_write_items"
    ],
    "sqs": [
        "send_message", "receive_message", "delete_message", "create_queue",
        "delete_queue", "list_queues", "get_queue_url", "purge_queue",
        "send_message_batch", "delete_message_batch", "change_message_visibility"
    ],
    "sns": [
        "publish", "subscribe", "create_topic", "delete_topic", "list_topics",
        "list_subscriptions", "unsubscribe", "confirm_subscription", "set_subscription_attributes"
    ],
    "iam": [
        "create_user", "delete_user", "list_users", "create_role", "delete_role",
        "attach_role_policy", "detach_role_policy", "create_policy", "get_user",
        "list_attached_role_policies", "list_roles", "assume_role"
    ],
    "cloudwatch": [
        "put_metric_data", "get_metric_statistics", "list_metrics", "describe_alarms",
        "put_metric_alarm", "delete_alarms", "set_alarm_state"
    ],
    "logs": [
        "create_log_group", "create_log_stream", "put_log_events", "get_log_events",
        "describe_log_groups", "describe_log_streams", "filter_log_events", "delete_log_group"
    ],
    "secretsmanager": [
        "get_secret_value", "create_secret", "delete_secret", "update_secret",
        "list_secrets", "describe_secret", "rotate_secret"
    ],
    "ssm": [
        "get_parameter", "get_parameters", "put_parameter", "delete_parameter",
        "describe_parameters", "get_parameters_by_path", "send_command"
    ],
    "ses": [
        "send_email", "send_raw_email", "verify_email_identity", "list_identities",
        "create_template", "send_templated_email"
    ],
    "kinesis": [
        "put_record", "put_records", "get_records", "get_shard_iterator",
        "describe_stream", "create_stream", "delete_stream", "list_streams"
    ],
    "stepfunctions": [
        "start_execution", "describe_execution", "stop_execution", "list_executions",
        "create_state_machine", "delete_state_machine", "describe_state_machine"
    ],
    "cognito-idp": [
        "sign_up", "confirm_sign_up", "initiate_auth", "respond_to_auth_challenge",
        "admin_create_user", "admin_delete_user", "admin_get_user", "list_users"
    ],
    "cloudformation": [
        "create_stack", "delete_stack", "update_stack", "describe_stacks",
        "list_stacks", "describe_stack_events", "get_template"
    ],
    "rds": [
        "create_db_instance", "delete_db_instance", "describe_db_instances",
        "start_db_instance", "stop_db_instance", "modify_db_instance", "create_db_snapshot"
    ],
    "ecs": [
        "run_task", "stop_task", "describe_tasks", "list_tasks",
        "create_service", "update_service", "describe_services", "list_services",
        "register_task_definition", "describe_task_definition"
    ],
    "ecr": [
        "get_authorization_token", "describe_repositories", "create_repository",
        "delete_repository", "describe_images", "put_image"
    ],
    "apigateway": [
        "create_rest_api", "get_rest_apis", "create_resource", "put_method",
        "create_deployment", "get_stages"
    ],
    "elasticache": [
        "create_cache_cluster", "delete_cache_cluster", "describe_cache_clusters",
        "create_replication_group"
    ],
    "route53": [
        "change_resource_record_sets", "list_hosted_zones", "get_hosted_zone",
        "create_hosted_zone"
    ],
    "cloudfront": [
        "create_distribution", "get_distribution", "list_distributions",
        "create_invalidation"
    ],
    "athena": [
        "start_query_execution", "get_query_execution", "get_query_results",
        "stop_query_execution"
    ],
    "glue": [
        "start_job_run", "get_job_run", "create_job", "get_tables",
        "get_databases", "create_crawler", "start_crawler"
    ],
    "bedrock-runtime": [
        "invoke_model", "invoke_model_with_response_stream"
    ],
}


def index_package(package_name: str, package_config: dict) -> Generator[dict, None, None]:
    """
    Index all functions and classes in a package.
    
    Yields:
        Dicts with: id, name, module, docstring, metadata
    """
    for submodule_name in package_config.get("submodules", [package_name]):
        try:
            module = importlib.import_module(submodule_name)
        except Exception:
            # Skip any package that fails to import (missing, version conflicts, etc.)
            continue
        
        for name, obj in inspect.getmembers(module):
            if name.startswith("_"):
                continue
            
            try:
                # Functions
                if callable(obj) and not inspect.isclass(obj):
                    yield {
                        "id": f"{submodule_name}.{name}",
                        "name": name,
                        "module": package_name,
                        "docstring": (inspect.getdoc(obj) or "")[:500],
                        "metadata": {
                            "type": "function",
                            "source": package_name,
                            "description": package_config.get("description", "")
                        }
                    }
                
                # Classes
                elif inspect.isclass(obj):
                    yield {
                        "id": f"{submodule_name}.{name}",
                        "name": name,
                        "module": package_name,
                        "docstring": (inspect.getdoc(obj) or "")[:500],
                        "metadata": {"type": "class", "source": package_name}
                    }
                    
                    # Index class methods
                    for method_name, method in inspect.getmembers(obj):
                        if not method_name.startswith("_") and callable(method):
                            yield {
                                "id": f"{submodule_name}.{name}.{method_name}",
                                "name": method_name,
                                "module": f"{package_name}.{name}",
                                "docstring": (inspect.getdoc(method) or "")[:300],
                                "metadata": {"type": "method", "class": name, "source": package_name}
                            }
            except Exception:
                continue


def index_boto3_clients() -> Generator[dict, None, None]:
    """
    Index common boto3 client methods.
    These are dynamically generated and hard to introspect, so we add them explicitly.
    """
    for service, methods in BOTO3_CLIENT_METHODS.items():
        for method in methods:
            # Full path version
            yield {
                "id": f"boto3.client.{service}.{method}",
                "name": method,
                "module": f"boto3.{service}",
                "docstring": f"AWS {service.upper()} client method: {method}. See AWS documentation for details.",
                "metadata": {
                    "type": "method",
                    "source": "boto3",
                    "service": service,
                    "description": f"AWS {service.upper()} method"
                }
            }
            
            # Short version (how developers commonly reference them)
            yield {
                "id": f"{service}.{method}",
                "name": method,
                "module": service,
                "docstring": f"AWS {service.upper()} client method: {method}",
                "metadata": {
                    "type": "method",
                    "source": "boto3",
                    "service": service
                }
            }
            
            # Also add s3_client.method format
            yield {
                "id": f"{service}_client.{method}",
                "name": method,
                "module": f"{service}_client",
                "docstring": f"AWS {service.upper()} client method: {method}",
                "metadata": {
                    "type": "method",
                    "source": "boto3",
                    "service": service
                }
            }


def index_packages(packages: List[str] = None, progress_callback=None) -> int:
    """
    Index specified packages (or all popular packages).
    
    Args:
        packages: List of package names to index (None = all popular packages)
        progress_callback: Optional callback(package_name, count)
        
    Returns:
        Total number of entries indexed
    """
    from ..core.embeddings import get_embeddings_manager
    
    manager = get_embeddings_manager()
    target_packages = packages or list(POPULAR_PACKAGES.keys())
    total_indexed = 0
    
    for package_name in target_packages:
        if package_name not in POPULAR_PACKAGES:
            continue
        
        try:
            config = POPULAR_PACKAGES[package_name]
            batch = list(index_package(package_name, config))
            
            if batch:
                manager.add_functions_batch(batch)
                total_indexed += len(batch)
            
            if progress_callback:
                progress_callback(package_name, total_indexed)
        except Exception as e:
            # Skip packages that fail to index (version conflicts, missing deps, etc.)
            if progress_callback:
                progress_callback(f"{package_name} (skipped)", total_indexed)
            continue
    
    # Always index boto3 client methods
    if "boto3" in target_packages or packages is None:
        boto3_batch = list(index_boto3_clients())
        if boto3_batch:
            manager.add_functions_batch(boto3_batch)
            total_indexed += len(boto3_batch)
    
    return total_indexed


def get_supported_packages() -> list:
    """Get list of supported package names."""
    return list(POPULAR_PACKAGES.keys())


if __name__ == "__main__":
    print("Supported packages:")
    for pkg in sorted(POPULAR_PACKAGES.keys()):
        print(f"  - {pkg}: {POPULAR_PACKAGES[pkg].get('description', '')}")
    print(f"\nTotal: {len(POPULAR_PACKAGES)} packages")
