// pencarian/pages/RiwayatMenu0487.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatMenu0487(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.title'));
  // TODO: t('pencarian.footer.help') belum ada terjemahan untuk mitra
  lines.push(t("pencarian.header.action", { amount: fmtRp(total) }));
  lines.push(t('pencarian.error.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.header.cta'));
  lines.push(t('pencarian.form.notice'));
  return lines;
}

