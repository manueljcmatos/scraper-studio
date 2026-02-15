from flask import Blueprint, request, jsonify
from ..scraper import Scraper
from ..models import ScrapingJob
import uuid

bp = Blueprint("api", __name__)

# In-memory storage (replace with DB in production)
jobs = {}
results = {}


@bp.route("/scrape", methods=["POST"])
def scrape():
    """Execute a one-time scrape."""
    data = request.json
    url = data.get("url")
    selectors = data.get("selectors", [])
    options = data.get("options", {})

    if not url:
        return jsonify({"error": "URL is required"}), 400

    scraper = Scraper()
    try:
        result = scraper.scrape(url, selectors, **options)
        return jsonify({"success": True, "data": result, "count": len(result)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.route("/scrape/preview", methods=["POST"])
def preview():
    """Preview scraping results for a selector."""
    data = request.json
    url = data.get("url")
    selector = data.get("selector")
    selector_type = data.get("type", "css")

    if not url or not selector:
        return jsonify({"error": "URL and selector are required"}), 400

    scraper = Scraper()
    try:
        elements = scraper.preview(url, selector, selector_type)
        return jsonify({"success": True, "elements": elements, "count": len(elements)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.route("/jobs", methods=["GET"])
def list_jobs():
    """List all scraping jobs."""
    return jsonify(list(jobs.values()))


@bp.route("/jobs", methods=["POST"])
def create_job():
    """Create a new scraping job."""
    data = request.json
    job_id = str(uuid.uuid4())[:8]
    job = ScrapingJob(
        id=job_id,
        name=data.get("name", "Untitled"),
        url=data.get("url"),
        selectors=data.get("selectors", []),
        schedule=data.get("schedule"),
        options=data.get("options", {}),
    )
    jobs[job_id] = job.to_dict()
    return jsonify(job.to_dict()), 201


@bp.route("/jobs/<job_id>", methods=["GET"])
def get_job(job_id):
    """Get a specific scraping job."""
    job = jobs.get(job_id)
    if not job:
        return jsonify({"error": "Not found"}), 404
    return jsonify(job)


@bp.route("/jobs/<job_id>", methods=["PUT"])
def update_job(job_id):
    """Update a scraping job."""
    if job_id not in jobs:
        return jsonify({"error": "Not found"}), 404

    data = request.json
    job = jobs[job_id]
    job["name"] = data.get("name", job["name"])
    job["url"] = data.get("url", job["url"])
    job["selectors"] = data.get("selectors", job["selectors"])
    job["schedule"] = data.get("schedule", job["schedule"])
    job["options"] = data.get("options", job["options"])
    jobs[job_id] = job
    return jsonify(job)


@bp.route("/jobs/<job_id>", methods=["DELETE"])
def delete_job(job_id):
    """Delete a scraping job."""
    if job_id in jobs:
        del jobs[job_id]
        return jsonify({"message": "Deleted"})
    return jsonify({"error": "Not found"}), 404


@bp.route("/jobs/<job_id>/run", methods=["POST"])
def run_job(job_id):
    """Run a specific scraping job."""
    job = jobs.get(job_id)
    if not job:
        return jsonify({"error": "Not found"}), 404

    scraper = Scraper()
    try:
        data = scraper.scrape(job["url"], job["selectors"], **job.get("options", {}))
        result_id = str(uuid.uuid4())[:8]
        results[result_id] = {
            "job_id": job_id,
            "data": data,
            "count": len(data),
        }
        return jsonify({
            "success": True,
            "result_id": result_id,
            "data": data,
            "count": len(data),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.route("/results", methods=["GET"])
def list_results():
    """List all scraping results."""
    summary = []
    for rid, result in results.items():
        summary.append({
            "id": rid,
            "job_id": result["job_id"],
            "count": result["count"],
        })
    return jsonify(summary)


@bp.route("/results/<result_id>", methods=["GET"])
def get_result(result_id):
    """Get a specific scraping result."""
    result = results.get(result_id)
    if not result:
        return jsonify({"error": "Not found"}), 404
    return jsonify(result)


@bp.route("/export/<result_id>", methods=["GET"])
def export_result(result_id):
    """Export scraping results in the requested format."""
    from ..exporter import Exporter

    fmt = request.args.get("format", "json")
    result = results.get(result_id)
    if not result:
        return jsonify({"error": "Not found"}), 404

    exporter = Exporter()
    return exporter.export(result["data"], fmt)
