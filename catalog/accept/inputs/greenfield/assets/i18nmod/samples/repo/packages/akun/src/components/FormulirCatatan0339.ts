// akun/components/FormulirCatatan0339.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirCatatan0339(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('akun.count.vouchers', items.length));
  lines.push(t ("akun.empty.note"));
  lines.push("pakai t('akun.detail.title') untuk teks");
  lines.push("pakai t('akun.banner.label') untuk teks");
  return lines;
}

