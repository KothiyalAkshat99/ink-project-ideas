// toko/utils/BannerDialog0194.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDialog0194(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('toko.detail.notice'));
  lines.push(t('toko.form.label'));
  // TODO: t('toko.empty.caption') belum ada terjemahan untuk mitra
  // TODO: t('toko.dialog.title') belum ada terjemahan untuk mitra
  lines.push(t("toko.list.subtitle"));
  return lines;
}

