// pengiriman/pages/DaftarFormulir0022.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFormulir0022(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.detail.action') untuk teks");
  lines.push(t('pengiriman.banner.notice', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.summary.hint", { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.header.cta') untuk teks");
  lines.push(
    tp(
      "pengiriman.count.photos",
      items.length,
    ),
  );
  return lines;
}

