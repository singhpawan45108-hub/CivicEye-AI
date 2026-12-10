/** Typed HTTP errors + async wrapper so route handlers stay linear. */
export class HttpError extends Error {
  constructor(status, code, message, details) {
    super(message);
    this.status = status;
    this.code = code;
    this.details = details;
  }
  static badRequest(msg = 'Bad request', details) {
    return new HttpError(400, 'BAD_REQUEST', msg, details);
  }
  static unauthorized(msg = 'Authentication required') {
    return new HttpError(401, 'UNAUTHORIZED', msg);
  }
  static forbidden(msg = 'Insufficient permissions') {
    return new HttpError(403, 'FORBIDDEN', msg);
  }
  static notFound(msg = 'Resource not found') {
    return new HttpError(404, 'NOT_FOUND', msg);
  }
  static conflict(msg = 'Resource already exists') {
    return new HttpError(409, 'CONFLICT', msg);
  }
  static tooLarge(msg = 'Payload too large') {
    return new HttpError(413, 'PAYLOAD_TOO_LARGE', msg);
  }
}

export const asyncHandler = (fn) => (req, res, next) =>
  Promise.resolve(fn(req, res, next)).catch(next);
