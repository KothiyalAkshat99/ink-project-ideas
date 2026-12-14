// pengiriman/utils/CatatanDaftar0197.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDaftar0197(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.help'));
  lines.push(t("pengiriman.error.notice"));
  lines.push("pakai t('pengiriman.detail.notice') untuk teks");
  lines.push(
    tp(
      'pengiriman.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pengiriman.footer.label'));
  // TODO: t('pengiriman.dialog.cta') belum ada terjemahan untuk mitra
  return lines;
}

