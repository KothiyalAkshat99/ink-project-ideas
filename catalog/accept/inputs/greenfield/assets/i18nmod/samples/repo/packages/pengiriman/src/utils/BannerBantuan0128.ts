// pengiriman/utils/BannerBantuan0128.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerBantuan0128(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.error.help"));
  lines.push(t('pengiriman.summary.title'));
  lines.push(t('pengiriman.detail.action'));
  lines.push("pakai t('pengiriman.list.caption') untuk teks");
  // TODO: t('pengiriman.dialog.label') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.error.cta"));
  lines.push(t('pengiriman.summary.notice'));
  return lines;
}

