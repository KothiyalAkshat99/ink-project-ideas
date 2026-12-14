// toko/utils/InfoBanner0197.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBanner0197(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.error.label"));
  // TODO: t('toko.list.notice') belum ada terjemahan untuk mitra
  lines.push(t("toko.banner.caption"));
  lines.push(t("toko.footer.caption"));
  lines.push(t('toko.banner.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.detail.title'));
  return lines;
}

