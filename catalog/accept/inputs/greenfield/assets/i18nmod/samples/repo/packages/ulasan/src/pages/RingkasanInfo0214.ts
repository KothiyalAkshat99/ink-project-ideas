// ulasan/pages/RingkasanInfo0214.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanInfo0214(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.title'));
  lines.push(t('ulasan.error.notice', { amount: fmtRp(total) }));
  lines.push(t('ulasan.footer.cta'));
  lines.push(t('ulasan.empty.note'));
  lines.push(t("ulasan.footer.cta"));
  lines.push(t('ulasan.header.label'));
  // TODO: t('ulasan.footer.action') belum ada terjemahan untuk mitra
  return lines;
}

