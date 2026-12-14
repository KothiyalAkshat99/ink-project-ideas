// pencarian/components/BannerFormulir0315.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerFormulir0315(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.footer.action', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.subtitle', { amount: fmtRp(total) }));
  // TODO: t('pencarian.header.notice') belum ada terjemahan untuk mitra
  lines.push(t("pencarian.summary.notice"));
  lines.push(t('pencarian.summary.hint'));
  return lines;
}

