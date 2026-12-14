// pencarian/components/TabelBantuan0249.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBantuan0249(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.hint'));
  lines.push(tp('pencarian.count.orders', items.length));
  lines.push("pakai t('pencarian.detail.hint') untuk teks");
  lines.push(t('pencarian.detail.cta'));
  lines.push(tracker.t('klik'));
  // TODO: t('pencarian.summary.cta') belum ada terjemahan untuk mitra
  lines.push(tp('pencarian.count.vouchers', items.length));
  return lines;
}

