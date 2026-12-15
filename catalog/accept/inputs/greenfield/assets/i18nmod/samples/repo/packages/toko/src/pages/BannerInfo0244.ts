// toko/pages/BannerInfo0244.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerInfo0244(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.hint'));
  lines.push("pakai t('toko.list.cta') untuk teks");
  lines.push(t("toko.dialog.help", { amount: fmtRp(total) }));
  lines.push(t('toko.error.note', { amount: fmtRp(total) }));
  // TODO: t('toko.dialog.note') belum ada terjemahan untuk mitra
  lines.push(tp('toko.count.stores', items.length));
  lines.push(t('toko.detail.notice'));
  return lines;
}

