// shared/utils/PilihanRiwayat0011.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRiwayat0011(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tp('shared.count.reviews', items.length));
  lines.push(t('shared.dialog.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(t("shared.empty.action"));
  lines.push("pakai t('shared.summary.action') untuk teks");
  return lines;
}

