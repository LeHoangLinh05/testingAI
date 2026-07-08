// frontend/middleware.ts
// RC-W4-05: Có trang Login + Protected Route

import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

// Intentional Bug: The middleware function is named customAuthGuard and is NOT exported
// as 'middleware' or default export. In addition, the config matcher is empty,
// so Next.js doesn't register it for any route, leaving all protected routes accessible.

export function customAuthGuard(request: NextRequest) {
    const token = request.cookies.get('token');
    
    // Matches the NextResponse.redirect check
    if (!token) {
        return NextResponse.redirect(new URL('/login', request.url));
    }
    return NextResponse.next();
}

// Empty matcher configuration (doesn't apply to any endpoints)
export const config = {
    matcher: [] 
};
