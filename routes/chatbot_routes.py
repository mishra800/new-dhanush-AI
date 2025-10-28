# routes/chatbot_routes.py
from flask import Blueprint, render_template, request, jsonify, current_app
from ai_engines.chatbot_llm import ingest_document, retrieve_context, generate_answer, get_collection
from database.db import db
from models.chatbot_model import ChatSession, ChatMessage
from utils.file_utils import save_upload_file, allowed_file
import os, json

chat_bp = Blueprint("chatbot", __name__, template_folder="../templates", static_folder="../static")

@chat_bp.route("/chat")
def chat_ui():
    return render_template("chatbot/chatbot_ui.html")

@chat_bp.route("/chat/upload", methods=["POST"])
def chat_upload():
    if 'file' not in request.files:
        return jsonify({"ok": False, "error": "no_file"}), 400
    f = request.files['file']
    if f.filename == "":
        return jsonify({"ok": False, "error": "empty_filename"}), 400
    if not allowed_file(f.filename):
        return jsonify({"ok": False, "error": "extension_not_allowed"}), 400
    path, original = save_upload_file(f)
    meta = {"uploader": request.form.get("uploader", "anonymous")}
    r = ingest_document(path, doc_id=original, metadata=meta)
    return jsonify(r)

@chat_bp.route("/chat/query", methods=["POST"])
def chat_query():
    payload = request.json or {}
    q = payload.get("question") or ""
    session_id = payload.get("session_id")
    top_k = int(payload.get("top_k", 4))
    use_openai = payload.get("use_openai", True)

    if not q:
        return jsonify({"ok": False, "error": "empty_question"}), 400

    # retrieve context
    ctx = retrieve_context(q, top_k=top_k)

    # generate answer
    ans = generate_answer(q, ctx, use_openai=use_openai)

    # persist to ChatSession & ChatMessage
    if session_id:
        sess = ChatSession.query.get(session_id)
    else:
        sess = ChatSession()
        db.session.add(sess)
        db.session.commit()
    # user message
    um = ChatMessage(session_id=sess.id, role="user", text=q)
    db.session.add(um)
    # assistant message
    am = ChatMessage(session_id=sess.id, role="assistant", text=ans)
    db.session.add(am)
    db.session.commit()

    return jsonify({"ok": True, "answer": ans, "session_id": sess.id, "context": ctx})

@chat_bp.route("/chat/history/<int:session_id>")
def chat_history(session_id):
    sess = ChatSession.query.get_or_404(session_id)
    msgs = sess.messages.order_by(ChatMessage.created_at.asc()).all()
    out = [{"role": m.role, "text": m.text, "created_at": m.created_at.isoformat()} for m in msgs]
    return jsonify({"session_id": sess.id, "messages": out})

@chat_bp.route("/chat/collections")
def chat_collections():
    coll = get_collection()  # returns collection object
    # get basic stats if supported
    try:
        stats = coll.count()
    except Exception:
        stats = None
    return jsonify({"ok": True, "collection": "hr_docs", "stats": stats})
