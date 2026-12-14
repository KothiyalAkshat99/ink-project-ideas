// pencarian/components/InfoBantuan0036.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBantuan0036(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.empty.label') untuk teks");
  lines.push(t('pencarian.banner.label'));
  lines.push(t('pencarian.banner.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("pencarian.dialog.caption"));
  // TODO: t('pencarian.banner.help') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.form.help'));
  return lines;
}

