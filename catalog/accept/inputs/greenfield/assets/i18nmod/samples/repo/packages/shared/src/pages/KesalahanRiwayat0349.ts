// shared/pages/KesalahanRiwayat0349.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRiwayat0349(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.action', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.detail.label'));
  lines.push(t("shared.summary.help", { amount: fmtRp(total) }));
  lines.push(t('shared.empty.caption'));
  lines.push(t('shared.summary.help', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.dialog.notice') untuk teks");
  return lines;
}

