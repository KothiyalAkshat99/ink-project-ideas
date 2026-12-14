// promo/utils/KesalahanRiwayat0089.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRiwayat0089(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('promo.error.note'));
  lines.push("pakai t('promo.dialog.title') untuk teks");
  lines.push(t('promo.footer.label'));
  lines.push(tracker.t('klik'));
  return lines;
}

