// toko/pages/BannerKesalahan0430.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKesalahan0430(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.header.help'));
  lines.push(t('toko.empty.label', { amount: fmtRp(total) }));
  lines.push(t('toko.header.title', { amount: fmtRp(total) }));
  lines.push("pakai t('toko.banner.notice') untuk teks");
  lines.push(t('toko.error.note'));
  lines.push(t("toko.summary.notice", { amount: fmtRp(total) }));
  return lines;
}

