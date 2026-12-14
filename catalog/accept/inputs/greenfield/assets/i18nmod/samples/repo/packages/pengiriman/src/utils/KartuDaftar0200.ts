// pengiriman/utils/KartuDaftar0200.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDaftar0200(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.subtitle'));
  lines.push(t('pengiriman.footer.cta'));
  lines.push(t('pengiriman.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.hint'));
  lines.push("pakai t('pengiriman.detail.title') untuk teks");
  // TODO: t('pengiriman.dialog.help') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.banner.notice"));
  return lines;
}

