// promo/components/KosongInfo0168.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongInfo0168(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.banner.hint'));
  // TODO: t('promo.footer.note') belum ada terjemahan untuk mitra
  // TODO: t('promo.detail.help') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t("promo.footer.note"));
  lines.push(t("promo.header.action"));
  // TODO: t('promo.header.notice') belum ada terjemahan untuk mitra
  return lines;
}

