// promo/components/DaftarTabel0216.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTabel0216(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.footer.cta') untuk teks");
  // TODO: t('promo.list.action') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('promo.dialog.hint'));
  return lines;
}

